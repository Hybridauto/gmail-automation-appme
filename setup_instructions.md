# Gmail Automation Setup Instructions

## Overview
This Gmail automation system will help you automatically respond to emails from the stepmom as different characters (Gracie, Willa, Cash, and Zane) with human-in-the-loop approval.

## Prerequisites
1. Gmail account with API access enabled
2. Google Cloud Project with Gmail API enabled
3. OAuth 2.0 credentials

## Setup Steps

### 1. Google Cloud Console Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"

### 2. Create OAuth 2.0 Credentials
1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth 2.0 Client IDs"
3. Choose "Desktop application"
4. Download the credentials file
5. Rename it to `credentials.json` and place it in the `/home/ubuntu/gmail_automation/` directory

### 3. Install Dependencies
```bash
cd /home/ubuntu/gmail_automation
source venv/bin/activate
pip install -r requirements.txt
```

### 4. First Run Authentication
```bash
python src/main.py
```

The first time you run the application, it will:
1. Open a browser window for Gmail authentication
2. Ask you to grant permissions to read and send emails
3. Save the authentication token for future use

### 5. Configure the Automation
1. Open the web interface at `http://localhost:5000/api/automation/dashboard`
2. Click "Configure Settings"
3. Enter:
   - Stepmom's email address
   - Subject keywords to monitor (e.g., "kids", "family", "love")
   - Content keywords to look for (e.g., "miss you", "how are you")

### 6. Test the System
1. Have the stepmom send a test email with the configured keywords
2. Click "Check for New Emails" in the dashboard
3. Review the generated response
4. Approve or reject the email

## How It Works

### Email Monitoring
- The system checks for new emails matching your criteria
- It looks for specific subject keywords AND content keywords
- Only emails from the stepmom's address are processed

### Character Selection
- The system automatically selects which character should respond
- Selection is based on email content and context
- You can override this during the approval process

### Human-in-the-Loop
- All generated responses require your approval before sending
- You can edit the subject and content before approving
- You can reject responses and add notes
- The system tracks all activities in logs

### Character Personalities

**Gracie (8 years old)**
- Curious and energetic
- Uses simple words, gets excited
- Asks lots of questions
- Very affectionate and loving

**Willa (10-11 years old)**
- More mature and responsible
- Acts as big sister to Gracie
- Thoughtful and caring
- Sometimes tries to sound grown-up

**Cash (12-13 years old)**
- The oldest and most responsible
- Sometimes acts like a little adult
- Protective of all siblings
- More mature vocabulary

**Zane (Baby/toddler)**
- Too young to write emails
- Responses written by older siblings on his behalf
- Updates about baby milestones and activities

## Security Notes
- Keep your `credentials.json` and `token.json` files secure
- Never share these files or commit them to version control
- The system only accesses emails from the specified stepmom address
- All email activities are logged for audit purposes

## Troubleshooting

### Authentication Issues
- Delete `token.json` and re-run the application to re-authenticate
- Make sure the Gmail API is enabled in your Google Cloud project
- Check that your OAuth consent screen is properly configured

### Email Not Being Detected
- Verify the stepmom's email address is correct
- Check that subject and content keywords match the actual emails
- Look at the logs to see what emails are being processed

### Sending Issues
- Make sure you have the "Send" scope enabled in your OAuth setup
- Check that the Gmail API quotas haven't been exceeded
- Verify the email addresses are valid

## Scheduling
To run this automation on a schedule, you can:
1. Use the built-in scheduling feature (if implemented)
2. Set up a cron job to call the check-emails endpoint
3. Use a task scheduler to run the application periodically

## Support
If you encounter issues:
1. Check the application logs
2. Review the email activity logs in the dashboard
3. Verify your Google Cloud Console settings
4. Test with a simple email first

