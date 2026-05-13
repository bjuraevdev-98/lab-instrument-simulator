# Lab Instrument Workflow Simulator

## Overview

This is a small Python-based simulator for on-device lab instrument software.

I built this project to familiarize myself with the type of software used in lab automation devices, including protocol execution, state management, simulated hardware control, local logging, and error recovery.

## Why I Built This

Zymo Research's Software Engineer - Lab Automation Instrument role focuses on software that runs directly on lab benchtop devices. The role includes workflow execution, touchscreen UI, state management, hardware control integration, local data handling, logging, and error reporting.

This project is my first step toward understanding that type of software.

## Current Features

- Loads lab protocols from JSON
- Executes protocol steps sequentially
- Uses a simple instrument state machine
- Simulates hardware actions
- Simulates hardware timeout errors
- Logs protocol activity to a local file
- Supports basic retry and abort behavior

## Current Architecture

Protocol JSON → Protocol Engine → State Machine → Simulated Device Controller → Logs

## Tech Stack

- Python
- JSON
- Python logging
- Object-oriented design

## Local Persistence

The simulator uses SQLite for structured local protocol run history. This is closer to an on-device application because SQLite is embedded, file-based, and does not require a separate database server.

The app stores:
- Run ID
- Protocol ID
- Protocol name
- Start time
- End time
- Final status
- Completed steps
- Total steps
- Error message

Protocol definitions are stored separately in JSON because they behave like configuration files. Detailed event logs are written to a local log file.

## Testing

The project includes basic pytest coverage for:

- Valid and invalid state-machine transitions
- SQLite run-history creation and updates
- Protocol definition validation

Tests can be run with:

```bash
pytest