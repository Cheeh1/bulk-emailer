# Bulk Cold Email Outreach System

A production-ready Python application for sending personalized cold emails at scale using the Brevo (Sendinblue) API, with built-in warm-up management, rate limiting, and bounce suppression.

## 🚀 Features

- **Brevo API Integration** - Uses REST API for reliable delivery
- **Gradual Warm-up** - Automatically increases daily send limits to build sender reputation
- **Rate Limiting** - Random delays between sends to avoid spam filters
- **Template Rotation** - Randomly rotates between multiple email templates
- **Personalization** - Dynamic variable substitution from lead data
- **Bounce Suppression** - Automatically tracks and skips bounced emails
- **Comprehensive Logging** - Detailed logs of all sending activity
- **CSV Lead Management** - Easy lead import from CSV files

## 📋 Requirements

- Python 3.10+
- Brevo account with API key
- Verified sender email in Brevo

## 🛠️ Installation

1. **Clone or download this project**

2. **Install dependencies:**
   ```bash
   cd bulk-emailer
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   
   Edit `.env` file with your settings:
   ```env
   BREVO_API_KEY=your_brevo_api_key_here
   FROM_EMAIL=hello@yourdomain.com
   FROM_NAME=Your Brand Name
   REPLY_TO=yourrealinbox@yourdomain.com
   DAILY_SEND_LIMIT=50
   MIN_DELAY_SECONDS=2
   MAX_DELAY_SECONDS=6
   WARMUP_MODE=true
   ```

4. **Set up your Brevo account:**
   - Verify your sender email in Brevo dashboard
   - Get your API key from Settings → SMTP & API

## 📁 Project Structure

```
bulk-emailer/
│
├── app/
│   ├── main.py              # Entry point
│   ├── config.py            # Configuration management
│   ├── brevo_client.py      # Brevo API wrapper
│   ├── email_sender.py      # Core sending logic
│   ├── template_engine.py   # Template rendering
│   ├── lead_loader.py       # CSV lead loading
│   ├── warmup_manager.py    # Warm-up scheduling
│   ├── rate_limiter.py      # Rate limiting
│   ├── suppression.py       # Bounce management
│   └── logger.py            # Centralized logging
│
├── templates/               # Email templates
│   ├── template_1.txt
│   ├── template_2.txt
│   └── template_3.txt
│
├── leads/
│   └── leads.csv           # Lead data
│
├── logs/                   # Generated logs
│   ├── send.log           # Application logs
│   ├── sent_emails.json   # Sent email tracking
│   └── suppression.json   # Bounce list
│
├── .env                    # Environment configuration
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 📝 Usage

### 1. Prepare Your Leads

Create or update `leads/leads.csv` with your lead data:

```csv
email,first_name,last_name,company,custom_note
john@company.com,John,Doe,Company Inc,your recent product launch
jane@startup.io,Jane,Smith,Startup XYZ,your impressive growth
```

**Required columns:**
- `email` - Recipient email address
- `first_name` - First name for personalization
- `last_name` - Last name
- `company` - Company name
- `custom_note` - Personalized note/reason for outreach

### 2. Create Email Templates

Add plain-text templates to `templates/` directory:

```
Subject: Your subject line with {{first_name}}

Hi {{first_name}},

Email body with {{company}} and {{custom_note}}.

Best,
{{sender_name}}
```

**Available variables:**
- `{{first_name}}` - Lead's first name
- `{{last_name}}` - Lead's last name
- `{{company}}` - Company name
- `{{custom_note}}` - Custom note from CSV
- `{{sender_name}}` - Your name (from config)
- `{{value_prop}}` - Value proposition (configurable)

### 3. Run the Application

```bash
cd bulk-emailer
python -m app.main
```

The application will:
1. Load configuration and validate settings
2. Check warm-up status and daily limits
3. Load leads from CSV
4. Display sending plan and ask for confirmation
5. Send emails with random delays
6. Log all activity

### 4. Monitor Progress

Check logs in real-time:
```bash
tail -f logs/send.log
```

## 🔥 Warm-up Schedule

When `WARMUP_MODE=true`, the system follows this schedule:

| Days | Daily Limit |
|------|-------------|
| 1-3  | 20 emails   |
| 4-7  | 40 emails   |
| 8-14 | 80 emails   |
| 15+  | Your configured `DAILY_SEND_LIMIT` |

The warm-up day counter starts from the first time you run the application.

### Reset Warm-up

To reset and start over from day 1, delete `logs/sent_emails.json`.

## 🛡️ Safety Features

### Bounce Suppression
- Automatically tracks bounced emails in `logs/suppression.json`
- Skips suppressed emails in future sends
- Manually add emails to suppression list if needed

### Rate Limiting
- Random delays between `MIN_DELAY_SECONDS` and `MAX_DELAY_SECONDS`
- Prevents burst sending that triggers spam filters
- Mimics natural human sending patterns

### Best Practices Built-in
- Plain text emails only (no HTML during warm-up)
- Proper Reply-To headers
- List-Unsubscribe headers
- Unique Message-IDs
- Open tracking only (no click tracking initially)
- Automatic unsubscribe footer

## 📊 Logging

### Console Output
Real-time status updates during sending

### Log Files

**`logs/send.log`** - Detailed activity log:
```
[2025-01-02 14:22] SENT → john@company.com (John Doe) [template: template_2.txt]
[2025-01-02 14:28] SKIPPED → jane@bounced.com [reason: suppressed]
[2025-01-02 14:30] ERROR → mike@invalid.com [error: invalid email]
```

**`logs/sent_emails.json`** - Sent email tracking and warm-up state

**`logs/suppression.json`** - Bounce and suppression list

## ⚙️ Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BREVO_API_KEY` | Your Brevo API key | Required |
| `FROM_EMAIL` | Sender email address | Required |
| `FROM_NAME` | Sender name | Required |
| `REPLY_TO` | Reply-to email address | Required |
| `DAILY_SEND_LIMIT` | Maximum sends per day (after warm-up) | 50 |
| `MIN_DELAY_SECONDS` | Minimum delay between sends | 2 |
| `MAX_DELAY_SECONDS` | Maximum delay between sends | 6 |
| `WARMUP_MODE` | Enable warm-up schedule | true |

### Advanced Configuration

Edit `app/config.py` or set additional environment variables:
- `LEADS_FILE` - Path to leads CSV
- `TEMPLATES_DIR` - Template directory
- `SENT_LOG_FILE` - Sent emails log
- `SUPPRESSION_FILE` - Suppression list
- `LOG_FILE` - Application log file

## 🔍 Troubleshooting

### "No valid leads to process"
- Check your CSV file exists at `leads/leads.csv`
- Verify CSV has required columns
- Ensure emails aren't already sent or suppressed

### "Daily limit reached"
- Wait until tomorrow
- Or disable warm-up mode and increase `DAILY_SEND_LIMIT`
- Or reset warm-up by deleting `logs/sent_emails.json`

### Brevo API Errors
- Verify your API key is correct (get it from Brevo dashboard → Settings → SMTP & API)
- Check sender email is verified in Brevo
- Ensure you're not exceeding Brevo's daily send limits
- Review Brevo account status

### Email Format Issues
- Ensure templates have "Subject:" on first line
- Check all variable placeholders are correct: `{{variable}}`
- Verify template files are saved as `.txt`

## 🚨 Important Notes

### Deliverability Rules
- **Never send attachments** during cold outreach
- **Limit URLs** to 1 per email (0 during warm-up)
- **Vary your messages** - use multiple templates
- **Personalize everything** - use all available data
- **Monitor your metrics** - watch bounce and spam rates
- **Respect unsubscribes** - honor opt-out requests immediately

### Legal Compliance
- Comply with CAN-SPAM Act (US)
- Comply with GDPR (EU)
- Comply with CASL (Canada)
- Include clear unsubscribe mechanism
- Honor opt-out requests within 10 days
- Only email businesses you have legitimate interest in contacting

### Brevo Best Practices
- Verify your sender email before sending
- Maintain list hygiene
- Remove bounces and invalid emails
- Monitor sender reputation
- Keep complaint rate low
- Gradually increase volume

## 🔑 Getting Your Brevo API Key

1. **Sign up for Brevo**: Go to https://www.brevo.com (free plan available with 300 emails/day)
2. **Verify your email**: Add and verify your sender email in the dashboard
3. **Get API Key**: 
   - Go to Settings → SMTP & API
   - Click "Generate a new API key"
   - Copy the API key
4. **Add to .env**: Paste the API key in your `.env` file as `BREVO_API_KEY`

## 🤝 Support

For issues or questions:
1. Check the logs in `logs/send.log`
2. Verify your configuration in `.env`
3. Review SendGrid activity dashboard
4. Check this README for troubleshooting tips

## 📄 License

This is a production-ready tool for legitimate cold email outreach. Use responsibly and in compliance with all applicable laws and regulations.

---

**Made with ❤️ for effective cold outreach**
