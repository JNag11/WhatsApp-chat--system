# WhatsApp Appointment Booking Chatbot

A chatbot project for helping users request and manage appointments through WhatsApp. The goal is to guide a user through a booking conversation, collect appointment details, and provide booking information.

> **Status:** In progress. See the repository for the features currently implemented.

## Planned features

- Guide users through an appointment booking conversation
- Collect details such as name, preferred date, and time
- Validate user input
- Confirm or summarize appointment requests
- Support rescheduling or cancellation

## Technology

- **Language:** [e.g., JavaScript / Python]
- **WhatsApp integration:** [e.g., WhatsApp Cloud API / Twilio]
- **Database:** [e.g., PostgreSQL / MongoDB] or *Not added yet*

## Run locally

1. Install Node.js.
2. Copy `.env.example` to `.env` and fill in your Meta WhatsApp credentials.
3. Install dependencies with `npm install`.
4. Start the server with `npm start`.
5. Configure a public HTTPS URL that forwards to this server, then set
   `https://YOUR_DOMAIN/webhook` as the webhook URL in your Meta app.
6. Set the same verify token in your Meta webhook settings and `.env`.

## Current limitations

This is a demo starter. It collects a name, preferred date, and preferred time,
but does not store bookings permanently or confirm appointment availability.
The session data is lost when the server restarts.

