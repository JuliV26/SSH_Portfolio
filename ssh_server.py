
import asyncio
import asyncssh
import os
import pty
import fcntl
import termios
import struct
import sys


HOST = "127.0.0.1"
PORT = 2222
MAX_CONNECTIONS = 10
connection_limit = asyncio.Semaphore(MAX_CONNECTIONS)
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_FILE = os.path.join(PROJECT_DIR, "main.py")
AUTHORIZED_KEYS = os.path.join(
    PROJECT_DIR, "authorized_keys", "portfolio_client.pub"
)
class PortfolioSSHServer(asyncssh.SSHServer):

    def connection_made(self, conn):
        print("New SSH connection received!")

    def connection_lost(self, exc):
        print("SSH connection closed.")
        
    def begin_auth(self, username):
     return True

async def main():
    async with asyncssh.create_server(
    PortfolioSSHServer,
    HOST,
    PORT,
    server_host_keys=["ssh_host_key"],
    authorized_client_keys=[AUTHORIZED_KEYS],
    process_factory=handle_client,
    line_editor=False

):
        print(f"SSH server running on {HOST}:{PORT}")

        await asyncio.Future()

async def handle_client(process):

    if connection_limit.locked():
        process.exit(1)
        return

    async with connection_limit:

        if process.command is not None:
            process.exit(1)
            return

        if process.subsystem is not None:
            process.exit(1)
            return

        if not process.term_type:
            process.exit(1)
            return

        term_size = process.term_size
        pid, master_fd = start_portfolio(process.term_type, term_size)

        input_task = asyncio.create_task(
            forward_input(process, master_fd)
        )

        output_task = asyncio.create_task(
            forward_output(process, master_fd)
        )

        try:
            done, pending = await asyncio.wait(
                [input_task, output_task],
                return_when=asyncio.FIRST_COMPLETED
            )

            if input_task in done and output_task not in done:
                os.kill(pid, 15)

            for task in pending:
                task.cancel()

            await asyncio.gather(*pending, return_exceptions=True)

        finally:
            os.close(master_fd)

            try:
                await asyncio.to_thread(os.waitpid, pid, 0)
            except ChildProcessError:
                pass


def start_portfolio(term_type, term_size):

    env = os.environ.copy()
    env["TERM"] = term_type or "xterm-256color"

    pid, master_fd = pty.fork()
    

    if pid == 0:
        os.chdir(PROJECT_DIR)
        os.execve(
            sys.executable,
            [sys.executable, MAIN_FILE],
            env
        )

    width, height, pixwidth, pixheight = term_size

    if width and height:
        fcntl.ioctl(
            master_fd,
            termios.TIOCSWINSZ,
            struct.pack("HHHH", height, width, pixheight, pixwidth)
        )

    return pid, master_fd

async def forward_input(process, master_fd):

    while True:
        try:
            data = await asyncio.wait_for(
            process.stdin.read(1024),
            timeout=300
                                         )

        except asyncssh.TerminalSizeChanged as exc:
            width = exc.width
            height = exc.height

            fcntl.ioctl(
                master_fd,
                termios.TIOCSWINSZ,
                struct.pack(
                    "HHHH",
                    height,
                    width,
                    exc.pixheight,
                    exc.pixwidth
                )
            )
            continue

        if not data:
            break

        os.write(master_fd, data.encode("utf-8"))

async def forward_output(process, master_fd):
    loop = asyncio.get_running_loop()
    output_queue = asyncio.Queue()
    finished = False

    def read_from_pty():
        nonlocal finished

        if finished:
            return

        try:
            data = os.read(master_fd, 4096)
        except BlockingIOError:
            return
        except OSError:
            data = None

        if data is None or data == b"":
            finished = True
            output_queue.put_nowait(None)
        else:
            output_queue.put_nowait(data)

    loop.add_reader(master_fd, read_from_pty)

    try:
        while True:
            data = await output_queue.get()

            if data is None:
                break

            process.stdout.write(
                data.decode("utf-8", errors="replace")
            )
            await process.stdout.drain()

    finally:
        loop.remove_reader(master_fd)



if __name__ == "__main__":
    asyncio.run(main())
