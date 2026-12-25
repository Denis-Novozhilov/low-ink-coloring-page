# Low-Ink Coloring Page

Version 1.2.0 prepares existing coloring pages for low-ink printing. It thins heavy outlines, turns solid fills into sparse hatching, and keeps the original layout, numbers, and palette.

[Read SKILL.md](low-ink-coloring-page/SKILL.md) · [Download the source ZIP](https://github.com/Denis-Novozhilov/low-ink-coloring-page/archive/refs/heads/main.zip)

## Install

- **ChatGPT.** Extract the source ZIP, then compress the inner `low-ink-coloring-page` folder as a ZIP. In ChatGPT on the web, open **Plugins → Skills → Add → Upload from your computer** and select that ZIP. [ChatGPT skill uploads](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
- **Codex.** Copy the inner `low-ink-coloring-page` folder into your project's `.agents/skills/` directory, or give the folder URL to the skill installer. [Codex skill locations](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
- **Other Agent Skills clients.** Install the inner folder using the client's skill loader. Keep `SKILL.md` and the `scripts/` directory together. [Agent Skills standard](https://agentskills.io/)

To update an existing installation, replace the previous copy of `low-ink-coloring-page` with the current folder.

## Use

Attach a JPG or PNG and ask to prepare it for low-ink printing, or say «примени навык раскраски». The final tone script uses Pillow. The optional thinning and hatching script also uses NumPy and SciPy.
