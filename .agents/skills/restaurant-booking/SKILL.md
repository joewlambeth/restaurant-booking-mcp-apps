---
name: restaurant-booking
description: Orchestrates restaurant search and booking using MCP tools. Use when the user wants to find, browse, or reserve a restaurant. Manages the full search → confirm → book workflow and enforces confirmation before any reservation is made.
compatibility: Requires the restaurant-platform MCP server (server.py) to be connected.
---

## Overview

This skill coordinates two MCP tools exposed by the restaurant-platform server:

| Tool | Purpose |
|------|---------|
| `restaurant_search` | Returns a list of restaurants matching city, state, and cuisine type |
| `restaurant_book` | Creates a reservation and launches an interactive booking confirmation app |

## Workflow

Follow these steps in order. Do not skip or reorder them.

### 1. Collect search criteria

Ask the user for:
- City
- State (2-letter abbreviation preferred, e.g. "TX")
- Cuisine type (e.g. "Italian", "Mexican", "Japanese")

If any of these are already present in the conversation, use them — don't re-ask.

### 2. Search for restaurants

Call `restaurant_search(city, state, cuisine_type)`.

Present the returned **names** to the user as a numbered list. **Never show or mention the internal IDs** — they are implementation details.

Example output to user:
> Here are some Italian restaurants in Austin, TX:
> 1. Asti Trattoria
> 2. Vespaio
> 3. Il Brutto

### 3. Confirm the restaurant choice

Ask the user which restaurant they'd like to book. Map their selection back to the correct internal ID from the search results (keep this mapping internal).

### 4. Collect booking details

Ask for the reservation **date** (YYYY-MM-DD) and **time** (e.g. "7:00 PM") if not already provided.

### 5. Confirm all details before booking

Summarize the full booking request and ask for explicit confirmation:

> You'd like to reserve a table at **Vespaio** on **2025-12-25** at **7:00 PM**. Shall I confirm this booking?

**Do not call `restaurant_book` until the user says yes.**

### 6. Book the reservation

Once confirmed, call `restaurant_book(restaurant_id, date, time)` with the internal ID. The MCP App will render a booking confirmation card inline in the conversation.

## Rules

- **IDs are internal.** Never display restaurant IDs to the user.
- **Confirm before booking.** Always get explicit customer confirmation before calling `restaurant_book`. This step is mandatory.
- **No partial bookings.** All three details — restaurant, date, and time — must be confirmed before booking.
- **No results?** If `restaurant_search` returns nothing useful, tell the user and offer to search with different criteria.
