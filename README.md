# Gmail Automation for Kids' Responses

A sophisticated email automation system that helps children (Gracie, Willa, Cash, and Zane) respond to their stepmom's emails with AI-generated, age-appropriate responses that require human approval before sending.

## 🌟 Features

- **Character-Based Responses**: Each child has a unique personality and communication style
- **Human-in-the-Loop**: All responses require approval before sending
- **Smart Email Detection**: Monitors for specific keywords in subject and content
- **Web Dashboard**: Easy-to-use interface for reviewing and approving emails
- **Automated Scheduling**: Can be set up to run automatically at regular intervals
- **Comprehensive Logging**: Tracks all email activities for audit purposes

## 👨‍👩‍👧‍👦 Characters

### Gracie (8 years old)
- Curious and energetic
- Uses simple words, gets excited
- Asks lots of questions
- Very affectionate and loving

### Willa (10-11 years old)
- More mature and responsible
- Acts as big sister to Gracie
- Thoughtful and caring
- Sometimes tries to sound grown-up

### Cash (12-13 years old)
- The oldest and most responsible
- Sometimes acts like a little adult
- Protective of all siblings
- More mature vocabulary

### Zane (Baby/toddler)
- Too young to write emails
- Responses written by older siblings on his behalf
- Updates about baby milestones and activities

## 🚀 Quick Start

### Prerequisites
1. Python 3.11+
2. Gmail account with API access
3. Google Cloud Project with Gmail API enabled

### Installation

1. **Clone or download the project**
   ```bash
   cd gmail_automation
   ```

2. **Set up virtual environment**
   ```bash
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Set up Gmail API credentials**
   - Follow the detailed instructions in `setup_instructions.md`
   - Place your `credentials.json` file in the project root

4. **Start the application**
   ```bash
   python src/main.py
   ```

5. **Open the dashboard**
   - Navigate to `http://localhost:5000/api/automation/dashboard`
   - Configure your settings (stepmom's email, keywords)
   - Start monitoring for emails!

## 📋 Configuration

### Email Monitoring Settings
- **Stepmom's Email**: The email address to monitor for incoming messages
- **Subject Keywords**: Keywords to look for in email subjects (e.g., "kids", "family", "love")
- **Content Keywords**: Keywords to look for in email content (e.g., "miss you", "how are you")

### Character Selection
The system automatically selects which character should respond based on:
- Email content analysis
- Context clues
- Random rotation for variety

## 🔄 Workflow

1. **Email Detection**: System monitors Gmail for new emails matching criteria
2. **Character Selection**: AI selects appropriate character to respond
3. **Response Generation**: AI generates age-appropriate response in character's voice
4. **Human Review**: Response appears in dashboard for approval
5. **Approval/Editing**: Human can approve, edit, or reject the response
6. **Sending**: Approved emails are sent as replies to the original message

## 🕐 Scheduling

### Manual Scheduling
Run the scheduler script manually:
```bash
python scheduler.py
```

### Automatic Scheduling
Use the cron setup script:
```bash
./cron_setup.sh
```

Choose from preset schedules:
- Every 15/30 minutes
- Every 1/2 hours
- Twice daily (9 AM and 6 PM)
- Once daily (9 AM)
- Custom schedule

## 🖥️ Dashboard Features

### Quick Actions
- **Check for New Emails**: Manually trigger email checking
- **Refresh Pending Emails**: Update the pending emails list
- **Configure Settings**: Set up monitoring parameters

### Email Review Interface
- View original email content
- See generated response
- Edit subject and content
- Add admin notes
- Approve or reject responses

### Character Tags
Each pending email shows which character will respond with color-coded tags:
- 🌸 Gracie (pink)
- 💙 Willa (blue)
- 💚 Cash (green)
- 💛 Zane (yellow)

## 🔧 Technical Details

### Architecture
- **Backend**: Flask web application
- **Database**: SQLite for storing configurations and pending emails
- **AI**: OpenAI GPT-4 for response generation
- **Email**: Gmail API for reading and sending emails

### File Structure
```
gmail_automation/
├── src/
│   ├── models/           # Database models
│   ├── routes/           # Flask routes
│   ├── services/         # Business logic
│   └── main.py          # Application entry point
├── venv/                # Virtual environment
├── scheduler.py         # Automated scheduling script
├── cron_setup.sh       # Cron job setup helper
└── setup_instructions.md # Detailed setup guide
```

### Security Features
- OAuth 2.0 authentication with Gmail
- Secure token storage
- Email sender verification
- Activity logging and audit trails

## 🛠️ Troubleshooting

### Common Issues

**Authentication Problems**
- Delete `token.json` and re-authenticate
- Verify Gmail API is enabled in Google Cloud Console
- Check OAuth consent screen configuration

**Emails Not Being Detected**
- Verify stepmom's email address is correct
- Check subject and content keywords match actual emails
- Review logs for processing details

**Sending Failures**
- Ensure Gmail API "Send" scope is enabled
- Check API quotas in Google Cloud Console
- Verify email addresses are valid

### Logs
- Application logs: `app.log`
- Scheduler logs: `automation_scheduler.log`
- Cron logs: `automation_cron.log`

## 📝 Customization

### Adding New Characters
1. Update `character_service.py` with new character definition
2. Add personality traits, interests, and communication style
3. Update the dashboard CSS for new character colors

### Modifying Response Generation
- Edit prompts in `character_service.py`
- Adjust AI model parameters (temperature, max_tokens)
- Add custom response templates

### Extending the Dashboard
- Modify `automation.py` route for new features
- Update the HTML template in the dashboard route
- Add new API endpoints as needed

## 🔒 Privacy & Security

- All emails are processed locally on your machine
- No email content is stored permanently (only temporarily for approval)
- Gmail API credentials are stored securely
- All communications use HTTPS/OAuth 2.0

## 📞 Support

For detailed setup instructions, see `setup_instructions.md`.

For technical issues:
1. Check the logs for error messages
2. Verify your Google Cloud Console settings
3. Test with a simple email first
4. Review the troubleshooting section

## 🎯 Future Enhancements

- Mobile-responsive dashboard
- Email templates and quick responses
- Advanced scheduling options
- Multi-language support
- Integration with other email providers
- Voice message transcription
- Photo sharing capabilities

---

**Note**: This system is designed to help maintain family connections while ensuring all communications are reviewed and approved by a responsible adult before sending.

