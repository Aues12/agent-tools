# Design Philosophy

Agent Tools is basically a gathering of small-scale, deterministic and manageable Python tools. Each "tool" is created for a specific, well-defined task. Tools in this repo standardize certain self-repeating agent tasks.

I, the author, have recognized that AI Agents write their own custom Python scripts to complete certain jobs. When asked to perform the same task again, they write yet another script. However, this is neither an efficient nor auditable way of tools usage. Instead, Agent Tools collects deterministic Python tools that are designed to be written in a manageable and orderly way.

## Semantic Observatory and Memory Files

When I first started this project, I was more interested in *exploring* agent usage, rather than having a specific goal in mind. I realized there is much unnecessary effort the AI Agent is putting in just to complete simple task. Since these tasks require agent to use custom scripts. 

I was also interested in how we should *guide* Agent's writing and programming process. AI does not specifically has a stylized way of writing code, but I do. Or rather, I have my own way of thinking, and there is an architecture that I dream of. How can I emphasize my own way of doing things to AI? Well, through ***memory***. Before starting any code-writing, I need to emphasize my ideas and record them in files.

The `memory` directory serves this purpose. I have chats in my GPT Conversation. When I decide a common understanding has been reached, or can be reached - which means I conveyed my ideas successfully to some degree - I ask GPT ("Astreae" is its given name) to create notes regarding the concept of discussion. Many of these (conceptual) notes are stored under `memory/semantic_observatory`. Please note that these files are extremely personally opinionated, since that's the whole point of their existence.

Some of these notes are then decided to be used as Procedural Memory - how things will be done in this project. These are located in `memory/procedural`.

Records of development are noted under `memory/project_memory`.

## Standards and Order

Every tool in the repo follows its shared `standards`. How tools are called (tool interfaces), data schemas, naming conventions and other conventions are documented in this section. The main idea here is to establish an order in interactions with and between tools.

Mainly, tools receive JSON input through *stdin* and return a JSON response through *stdout*. However, many of the tools can be called through a Python API and some support CLI command-line options.

