# Hackathon submission draft

## Project
VoiceMate AI — Business Receptionist & Order Tracking

## Track
Track 1 — Voice AI Agent Doing Real Work

## Short description
VoiceMate AI is a real-time AI receptionist that answers business phone calls, understands customer requests, checks purchase-order status, creates support tickets, and can route callers to a human team member. It combines Twilio Conversation Relay for speech recognition, natural voice output and turn-taking with an OpenAI-powered backend that executes real business actions.

## Problem
Small and mid-sized businesses receive repetitive calls about purchase orders, delivery status, service issues and follow-ups. These calls interrupt operations teams and often require staff to search multiple systems before responding.

## Solution
VoiceMate AI provides a single phone-based entry point. A caller can ask for an order update, provide a PO number, and receive a response based on the business database. If a caller needs help, the agent gathers the issue, creates a support ticket and returns its reference number. When appropriate, the caller can be transferred to a human.

## What makes it useful
- Real phone interaction rather than a text-only chatbot.
- Executes business actions through typed tools.
- Uses structured order data rather than hallucinating delivery updates.
- Supports escalation to a human.
- Can be connected to procurement, CRM, ERP or ticketing APIs.

## Technology
Twilio Programmable Voice, Twilio Conversation Relay, OpenAI API, Python, FastAPI, SQLAlchemy, SQLite/PostgreSQL and Docker.

## Demo script (2 minutes 30 seconds)
0:00–0:10 — Show the phone call connecting to VoiceMate AI.
0:10–0:45 — Ask: “Can you check purchase order PO-1001?” Show and hear the real seeded order status.
0:45–1:35 — Ask to raise a support ticket for a network issue. Give a customer name and issue description; show the generated ticket number in `/api/tickets`.
1:35–2:05 — Ask for a human representative and demonstrate the configured transfer (only if the transfer number is configured and tested).
2:05–2:30 — Show the architecture and GitHub repository.

## Links to fill before submission
- GitHub repository: [ADD PUBLIC REPOSITORY URL]
- Live phone number: [ADD TEST NUMBER]
- Hosted app / test instructions: [ADD PUBLIC APP URL]
- YouTube demo: [ADD PUBLIC VIDEO URL]
- Architecture: `README.md`

## Test credentials
Do not publish Twilio credentials, OpenAI API keys, database passwords or staff personal phone numbers. Provide only a public demo phone number and safe demo instructions. If a login is later added, create a limited demo account with synthetic data.
