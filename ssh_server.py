
import asyncio
import asyncssh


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
        server_host_keys=["ssh_host_key"]
    ):
        print(f"SSH server running on {HOST}:{PORT}")

        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
