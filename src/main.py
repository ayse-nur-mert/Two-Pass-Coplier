"""Derleyici arayüzünü başlatır."""

from src.ui.app import CompilerApp


def main() -> None:
    CompilerApp().run()


if __name__ == "__main__":
    main()
