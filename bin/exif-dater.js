#!/usr/bin/env node
// The npx entry point: checks prerequisites, runs the Python app through uv and opens the browser. It also
// starts the setup wizard.
import { spawn, spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const SETUP_COMMAND = "npx github:awalsh128/exif-dater setup";

const USAGE = `usage:
  exif-dater setup                                                  install the tools and sign in
  exif-dater <photo dir> [--tz OFFSET] [--notes FILE] [--no-open]   open the web page
  exif-dater analyze <photo dir> [options]                          estimate dates in the terminal
  exif-dater evaluate <photo dir> [options]                         test models in the terminal
  exif-dater <command> --help                                       list a command's options`;

const COMMANDS = ["analyze", "review", "evaluate"];

const TOOLS = [
  { name: "uv", check: "--version", install: "see https://docs.astral.sh/uv/", commands: COMMANDS },
  { name: "magick", check: "-version", install: "sudo apt install imagemagick", commands: COMMANDS },
  { name: "exiftool", check: "-ver", install: "sudo apt install libimage-exiftool-perl", commands: ["review"] },
];

const REVIEW_URL = /Review at (http:\/\/127\.0\.0\.1:\d+\/\?token=[\w-]+)\r?\n/;

function openBrowser(url) {
  const openers = { darwin: ["open"], win32: ["cmd", "/c", "start", ""] };
  const [program, ...first] = process.env.BROWSER
    ? [process.env.BROWSER]
    : (openers[process.platform] ?? ["xdg-open"]);
  const opener = spawn(program, [...first, url], { stdio: "ignore", detached: true });
  // The address is already printed, so a machine without a browser opener loses nothing.
  opener.on("error", () => {});
  opener.unref();
}

// The API key that setup.sh saves. Variables already set in the shell take priority over the file.
function savedSettings() {
  const config = process.env.XDG_CONFIG_HOME || join(homedir(), ".config");
  const file = join(config, "exif-dater", "env");
  return existsSync(file) ? ["--env-file", file] : [];
}

// Ctrl+C reaches the program too. Wait for it to finish saving instead of exiting first.
function exitWith(program) {
  process.on("SIGINT", () => {});
  process.on("SIGTERM", () => program.kill("SIGTERM"));
  program.on("exit", (code) => process.exit(code ?? 130));
}

function runSetup() {
  const script = fileURLToPath(new URL("../setup.sh", import.meta.url));
  const wizard = spawn("bash", [script], { stdio: "inherit" });
  wizard.on("error", (error) => {
    console.error(`error: couldn't start the setup wizard, which needs bash: ${error.message}`);
    process.exit(1);
  });
  exitWith(wizard);
}

function main(given) {
  if (given.length === 0 || given[0] === "--help" || given[0] === "-h") {
    console.log(USAGE);
    return given.length === 0 ? 2 : 0;
  }
  if (given[0] === "setup") {
    runSetup();
    return undefined;
  }
  const open = !given.includes("--no-open");
  const rest = given.filter((argument) => argument !== "--no-open");
  const args = COMMANDS.includes(rest[0]) ? rest : ["review", ...rest];
  const command = args[0];

  for (const tool of TOOLS.filter((needed) => needed.commands.includes(command))) {
    if (spawnSync(tool.name, [tool.check], { stdio: "ignore" }).error) {
      console.error(`error: ${tool.name} not found, install it: ${tool.install}`);
      console.error(`Or run the setup wizard: ${SETUP_COMMAND}`);
      return 1;
    }
  }

  const project = fileURLToPath(new URL("..", import.meta.url));
  const watchForUrl = command === "review" && open;
  const uvArguments = ["run", "--quiet", "--frozen", "--no-dev", "--project", project, ...savedSettings()];
  const app = spawn("uv", [...uvArguments, "exif-dater", ...args], {
    stdio: ["inherit", watchForUrl ? "pipe" : "inherit", "inherit"],
    env: { ...process.env, PYTHONUNBUFFERED: "1" },
  });

  if (watchForUrl) {
    let output = "";
    let opened = false;
    app.stdout.on("data", (chunk) => {
      process.stdout.write(chunk);
      if (opened) return;
      output += chunk;
      const match = REVIEW_URL.exec(output);
      if (match) {
        opened = true;
        openBrowser(match[1]);
      }
    });
  }

  exitWith(app);
  return undefined;
}

const status = main(process.argv.slice(2));
if (status !== undefined) process.exitCode = status;
