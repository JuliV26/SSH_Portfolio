
from pathlib import Path


from pathlib import Path

from textual.app import App, ComposeResult  
from textual.screen import Screen 
from textual.containers import Vertical, ScrollableContainer
from textual.widgets import Header, Footer, Static, Button 

from textual.binding import Binding 


class PortfolioHomeScreen(Screen):

    BINDINGS = [
        Binding("up", "previous_item", "Previous"),
        Binding("down", "next_item", "Next"),
        Binding("k", "previous_item", "Previous"),
        Binding("j", "next_item", "Next"),
    ]

    menu_ids = ["about", "projects", "skills", "contact"]

    def on_mount(self) -> None:
        self.selected_index = 0
        self.focus_selected()

    def action_next_item(self) -> None:
        self.selected_index = (
            self.selected_index + 1) % len(self.menu_ids)

        self.focus_selected()

    def action_previous_item(self) -> None:
        self.selected_index = (
            self.selected_index - 1
        ) % len(self.menu_ids)

        self.focus_selected()

    def focus_selected(self) -> None:
        button_id = self.menu_ids[self.selected_index]
        self.query_one(f"#{button_id}", Button).focus()

    def compose(self) -> ComposeResult:
        yield Header()

        art = Path("art.txt").read_text(encoding="utf-8")

        yield Static(art, id="portfolio-art")
        yield Static("Welcome to my digital portfolio!\n\n", id="welcome")

        with Vertical(id="menu"):
            yield Button("About Me", id="about")
            yield Button("My Projects", id="projects")
            yield Button("My Skills", id="skills")
            yield Button("Contact", id="contact")

        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        pages = {
            "about": (
                "ABOUT ME\n",
                "Hello! I'm Juliet, a Cybersecurity student.\n\n"
                "I'm interested in information security, programming "
                "and computer networks.\n\n"
                "I'm currently developing my skills in Python, "
                "Linux, networking and cybersecurity.\n\n"
                "I enjoy learning new technologies, solving problems "
                "and working on practical projects.",
            ),
            "projects": (
                "MY PROJECTS\n",
                "01 | SSH DIGITAL PORTFOLIO\n\n"
                "An interactive terminal-based portfolio built "
                "with Python and Textual.\n\n"
                "02 | LIARS' DICE\n\n"
                "A Python dice game.\n\n"
                "03 | MOVIE DATABASE\n\n"
                "A movie management project with features "
                "for adding, searching and sorting movies.",
            ),
            "skills": (
                "MY SKILLS\n",
                "PROGRAMMING\n"
                "- Python\n"
                "- Object-Oriented Programming\n\n"
                "OPERATING SYSTEMS\n"
                "- Linux fundamentals\n"
                "- Command-line basics\n\n"
                "NETWORKING\n"
                "- Network fundamentals\n"
                "- Network protocols\n\n"
                "CYBERSECURITY\n"
                "- Security fundamentals\n"
                "- Basic security tools",
            ),
            "contact": (
                "CONTACT",
                "Let's connect!\n\n"
                "GitHub:\n"
                "https://github.com/JuliV26\n\n"
                "LinkedIn:\n"
                "www.linkedin.com/in/juliet-valcheva-bg47262005\n\n"
                "Email:\n"
                "j.valcheva26@gmail.com\n\n"
                "Feel free to reach out!",
            ),
        }

        page = pages.get(event.button.id)

        if page:
            self.app.push_screen(
                PortfolioDetailScreen(page[0], page[1])
            )


class PortfolioDetailScreen(Screen):

    BINDINGS = [
        Binding("escape", "go_home", "Back"),
        Binding("backspace", "go_home", "Back"),
    ]

    def __init__(self, page_title: str, page_content: str):
        super().__init__()
        self.page_title = page_title
        self.page_content = page_content

    def on_mount(self) -> None:
        self.query_one("#home", Button).focus()

    def action_go_home(self) -> None:
        self.app.pop_screen()

    def compose(self) -> ComposeResult:
        yield Header()

        with ScrollableContainer(id="detail-container"):
            yield Static(self.page_title, id="page-title")
            yield Static(self.page_content, id="page-content")
            yield Button("← Back to Home", id="home")

        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "home":
            self.app.pop_screen()


class PortfolioApp(App):
    """Juliet's digital portfolio."""

    CSS_PATH = "design.css"
    TITLE = "Juliet's Digital Portfolio"
    SUB_TITLE = "Cybersecurity student"

    def on_mount(self) -> None:
        self.push_screen(PortfolioHomeScreen())


if __name__ == "__main__":
    app = PortfolioApp()
    app.run()
