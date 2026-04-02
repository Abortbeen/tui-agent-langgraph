"""Entry point for the TUI Code Agent."""

import argparse
import sys


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="tui-agent",
        description="A multi-model terminal coding agent built on LangGraph",
    )
    parser.add_argument(
        "--model",
        "-m",
        default=None,
        help="Model to use (e.g., claude-sonnet-4-20250514, gpt-4o, gemini-2.0-flash)",
    )
    parser.add_argument(
        "--provider",
        "-p",
        default=None,
        help="LLM provider (anthropic, openai, google, ollama)",
    )
    parser.add_argument(
        "--resume",
        "-r",
        default=None,
        help="Resume a previous session by thread ID",
    )
    parser.add_argument(
        "--workdir",
        "-w",
        default=None,
        help="Working directory (defaults to current directory)",
    )
    parser.add_argument(
        "--version",
        "-v",
        action="version",
        version="%(prog)s 0.1.0",
    )
    return parser.parse_args()


def main() -> None:
    """Main entry point."""
    args = parse_args()

    from tui_agent.config import Config

    config = Config.load()

    if args.model:
        config.default_model = args.model
    if args.provider:
        config.default_provider = args.provider
    if args.workdir:
        config.working_directory = args.workdir

    from tui_agent.app import TUIAgentApp

    app = TUIAgentApp(config=config, resume_thread=args.resume)
    app.run()


if __name__ == "__main__":
    main()
