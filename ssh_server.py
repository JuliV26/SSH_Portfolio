
import asyncio
import asyncssh
import os
import pty
import fcntl
import termios
import struct
import subprocess

HOST = "127.0.0.1"
PORT = 2222


class PortfolioSSHServer(asyncssh.SSHServer):

    def connection_made(self, conn):
        print("New SSH connection received!")

    def connection_lost(self, exc):
        print("SSH connection closed.")
        
    def begin_auth(self, username):
     return False


async def main():

   async with asyncssh.create_server(
    PortfolioSSHServer,
    HOST,
    PORT,
    server_host_keys=["ssh_host_key"],
    process_factory=handle_client,
    line_editor=False

):
        print(f"SSH server running on {HOST}:{PORT}")

        await asyncio.Future()

async def handle_client(process):

    if process.command is not None:
        process.exit(1)
        return

    if process.subsystem is not None:
        process.exit(1)
        return

    if not process.term_type:
        process.exit(1)
        return

    process.stdout.write(
        "Welcome to Juliet's SSH Portfolio!\r\n"
    )

    process.stdout.write(
        "SSH session established successfully!\r\n"
    )

    process.exit(0)



if __name__ == "__main__":
    asyncio.run(main())
