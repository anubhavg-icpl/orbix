import { describe, expect, test } from "bun:test";
import { checkExample, checkMarkdown, commandPage, type Reference } from "./docs";

const ref: Reference = {
  help: "Usage:\n  orbix-app status\n  orbix-app ls\n  orbix-app do <command> [args]\n  orbix-app commands\n  orbix-app --skill\n  orbix-app --version\n",
  commands: [{ name: "pane.split", about: "Split a pane.", args: [{ name: "direction", required: true }] }],
};

describe("CLI examples", () => {
  test("validates commands and named arguments without executing examples", () => {
    for (const source of ["orbix-app", "orbix-app ls", "orbix-app --help", "orbix-app --skill", "orbix-app do pane.split --direction right", `orbix-app do pane.split '{"direction":"right"}'`]) {
      expect(checkExample(source, ref)).toEqual([]);
    }
    expect(checkExample("orbix-app wat", ref)).toEqual(["unknown command or flag: wat"]);
    expect(checkExample("orbix-app ls && orbix-app wat", ref)).toEqual(["unknown command or flag: wat"]);
    expect(checkExample("orbix-app --wat", ref)).toHaveLength(1);
    expect(checkExample("orbix-app ls --wat", ref)).toHaveLength(1);
    expect(checkExample("orbix-app do pane.wat", ref)).toHaveLength(1);
    expect(checkExample("orbix-app do pane.split --wat right", ref)).toHaveLength(1);
    expect(checkExample("orbix-app do pane.split --direction=right", ref)).toContain("unknown flag for do: --direction=right");
    expect(checkExample("orbix-app do pane.split --direction='right'", ref)).toContain("unknown flag for do: --direction=right");
    expect(checkExample('orbix-app ls "--wat"', ref)).toEqual(["unknown flag for ls: --wat"]);
    expect(checkExample('orbix-app do pane.split "--wat" right', ref)).toEqual(["unknown flag for do: --wat"]);
    expect(checkExample('orbix-app do pane.split "--direction" "right"', ref)).toEqual([]);
    expect(checkExample("orbix-app do pane.split --direction", ref)).toEqual(["missing value for --direction"]);
  });

  test("ignores flags inside quotes and comments, and other programs", () => {
    expect(checkExample(`orbix-app do pane.split --direction '--not-a-flag' # --comment`, ref)).toEqual([]);
    expect(checkExample("curl --not-our-flag https://example.org", ref)).toEqual([]);
    expect(checkExample("orbix-app ls | other --not-our-flag", ref)).toEqual([]);
    expect(checkExample("orbix-app do pane.split --direction orbix-app", ref)).toEqual([]);
  });

  test("reports inline and fenced examples with file and line", () => {
    expect(checkMarkdown("README.md", "Text `orbix-app wat`.\n\n```sh\norbix-app ls --wat\n```", ref)).toEqual([
      "README.md:1: unknown command or flag: wat",
      "README.md:4: unknown flag for ls: --wat",
    ]);
    expect(checkMarkdown("docs/example.md", "~~~sh\norbix-app do pane.split \\\n  --wat right\n~~~", ref)).toEqual(["docs/example.md:2: unknown flag for do: --wat"]);
    expect(checkMarkdown("README.md", "Plain prose orbix-app wat is not code.", ref)).toEqual([]);
  });
});

test("command reference comes from the catalog", () => {
  const page = commandPage(ref.commands);
  expect(page).toContain("## `pane.split`");
  expect(page).toContain("| `direction` | yes |");
  expect(page).toContain("Split a pane.");
  expect(checkMarkdown("docs/commands.md", page, ref)).toEqual([]);
});

