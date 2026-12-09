# Installation

Agent Tools is a collection of independent tools rather than a single installable application. You can clone the repository and use its tools individually.

## Requirements

- Python 3.11 or later
- Git
- [uv](https://docs.astral.sh/uv/) (recommended for dependency management)

## Clone the Repository

```bash
git clone https://github.com/Aues12/agent-tools.git
cd agent-tools
```

## Set Up the Environment

To install the shared dependencies:

```bash
uv sync --locked --no-dev
```

For book-editing tools, which require additional dependencies:

```bash
uv sync --locked --no-dev --extra book-editing
```

Some tools can be used directly with Python without installing additional dependencies.

Individual requirements and supported interfaces are documented in each tool's local README.

## Using the Tools

Tools can be executed from the repository root through their respective entrypoints.

There is no central execution runtime required to use the tools.
