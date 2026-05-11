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

## Planned Improvements

- Add PyQt touchscreen-style UI
- Add local run history using SQLite
- Add more realistic error recovery
- Add unit tests with pytest
- Add simulated serial communication using pyserial