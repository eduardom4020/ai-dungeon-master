# Milestone 1, phase 7: the Creator in Godot (6 Dec 2026)

**Goal** (plan, section 6, step 7): the Creator's screens in the game window: start, review, gaps and done. The sound library screen belongs to phase 8.

## TL;DR

- **"Create a world..." on the start screen** opens the World Creator in the game window, with three choices:
  - **a new world from a few questions** (about a minute);
  - **a world from my own notes**: pick a folder in the system's folder picker;
  - **change the look of a world I already made**.
- **Every step is a card.** The steps scroll by as a log, and each question appears as a card:
  - a text answer, where Enter keeps the suggested one;
  - a choice, where the suggested option is marked;
  - **a core entity to review**, with its **provenance badge**: *Yours*, *Real world* or *The DM's*. Its sources are listed, with **Keep** or **Edit**.
  - **A contradiction:** the wiki's version and the DM's fix side by side, with **Keep mine**, **Use the DM's fix** and **Leave it unexplained**.
  - **A missing page:** **Write it**, **Leave it a mystery** or **Skip**.
  - **A proposed style:** the whole window takes it, with sample bubbles (narration, a character, a whisper).
- **Done:** the world's card and **Play it now**, which starts a game in the new world at once.
- **Stop** works at any point. A world that wasn't finished is deleted.
- **The game's panels hide while the Creator is open,** and come back when it closes.
- **The Creator's logic didn't change.** The service runs the same code as `creator.bat`, through a remote Interviewer. The command-line Creator still works.

## How it works

The Creator's code (`create_session.py`, `session_dev.py`, `creator_style.py`) talks to the person through an **Interviewer**. In the terminal, that's `print` and `input`.

- **New named steps.** The Interviewer gained `review`, `gap` and `done`, and `show_theme` where it's available. They were inline print-and-input code before; now each one can be shown as a card.
- **`poc/creator_remote.py`: `RemoteInterviewer`.** It sends each step to the window as a `creator` message, and waits for the window's `creator_answer`. A `creator_cancel` raises `Cancelled` inside the Creator, which deletes a world left half-made.
- **`poc/service.py`:**
  - `{"type": "create", "mode", "name", "wiki", "world"}` runs the Creator on the job thread;
  - answers and cancels are passed to it.
- **`game/creator_view.gd`:** the screen and its cards.
- **`game/main.gd`:**
  - the start screen's button;
  - opening and closing the Creator (it hides and restores the panels);
  - live style previews, then back to the window's own look;
  - **Play it now**, which goes straight into a new game.
- **The frozen service** now bundles the Creator's modules.

## Tests

- **Real model, a new world, through the window** (`--creator-test --creator-mode=new`): 4 checks, all OK.
  - It asked the four questions (answered: eerie, the 1920s, fictional, a lighthouse keeper's island), wrote 5 pages in about 45 s, and offered the style choices.
  - **Play it now** started a game in the new world.
- **Real model, a world from notes** (`--creator-mode=wiki`, with Ashwick's wiki as the notes folder): 4 checks, all OK.
  - It showed 8 review cards, 1 question (where the story starts), 5 missing-page cards, a live style preview and 2 style choices.
  - It saved the world, and **Play it now** started a game in it.
- **Real model, Stop halfway** (`--creator-cancel`, at the first review card): the Creator stopped, and the half-made world was deleted.
- **No model, every card** (`--demo-creator`, in medieval and cyberpunk): 8 checks, all OK.
  - review → Keep;
  - a contradiction → the DM's fix;
  - a gap → leave it a mystery;
  - a proposed style shown on the window, with the panels staying hidden;
  - done → Play;
  - closing restores the panels and the window's look.
- **The earlier tests:** the panels (12/12), the prompt (18/18 in medieval and noir), reveals (20/20), the leak test, the theme checks and the world-state tests all still pass.

## Found and fixed while testing

- **The side panels stayed open in the Creator.** They're now hidden, including when a style preview changes the window's look; that rebuild had first brought them back.
- **The style preview card landed after the question it belongs to.** It waited a frame before adding itself. It now takes its place first.
- **Log text on dark windows used the panels' colours,** and was too faint. It now uses colours checked against the window.
- **Terminal wording:**
  - hints like "(Enter keeps the proposal…)" in headings, removed;
  - labels "Built In" and "Svg", now "Built-in" and "SVG";
  - a doubled "??".
- **Two older tests depended on timing or on the real mouse.**
  - The prompt widths were compared to a layout measured too early; they're now compared to the layout as it is.
  - The panel drag's landing depends on where the PC's real cursor is; the test now accepts docking when the cursor sits on an edge.

## Not done, or later

- **The question "where does the story start?"** is still a text answer listing the places. It could be a list of buttons.
- **A sample world to start from**, the plan's third start option, is already on the start screen as "New game".
- **The sound library screen** comes with phase 8.
