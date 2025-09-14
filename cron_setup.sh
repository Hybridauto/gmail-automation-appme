#!/bin/bash

# Gmail Automation Cron Setup Script
# This script helps set up automated scheduling for the Gmail automation system

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCHEDULER_SCRIPT="$SCRIPT_DIR/scheduler.py"
VENV_PATH="$SCRIPT_DIR/venv/bin/activate"

echo "Gmail Automation Cron Setup"
echo "============================"
echo ""
echo "This script will help you set up automated scheduling for checking emails."
echo ""

# Check if scheduler script exists
if [ ! -f "$SCHEDULER_SCRIPT" ]; then
    echo "Error: scheduler.py not found at $SCHEDULER_SCRIPT"
    exit 1
fi

# Check if virtual environment exists
if [ ! -f "$VENV_PATH" ]; then
    echo "Error: Virtual environment not found at $VENV_PATH"
    exit 1
fi

echo "Available scheduling options:"
echo "1. Every 15 minutes"
echo "2. Every 30 minutes"
echo "3. Every hour"
echo "4. Every 2 hours"
echo "5. Twice daily (9 AM and 6 PM)"
echo "6. Once daily (9 AM)"
echo "7. Custom schedule"
echo ""

read -p "Choose an option (1-7): " choice

case $choice in
    1)
        CRON_SCHEDULE="*/15 * * * *"
        DESCRIPTION="every 15 minutes"
        ;;
    2)
        CRON_SCHEDULE="*/30 * * * *"
        DESCRIPTION="every 30 minutes"
        ;;
    3)
        CRON_SCHEDULE="0 * * * *"
        DESCRIPTION="every hour"
        ;;
    4)
        CRON_SCHEDULE="0 */2 * * *"
        DESCRIPTION="every 2 hours"
        ;;
    5)
        CRON_SCHEDULE="0 9,18 * * *"
        DESCRIPTION="twice daily at 9 AM and 6 PM"
        ;;
    6)
        CRON_SCHEDULE="0 9 * * *"
        DESCRIPTION="once daily at 9 AM"
        ;;
    7)
        echo ""
        echo "Enter custom cron schedule (format: minute hour day month weekday)"
        echo "Examples:"
        echo "  0 */4 * * *     (every 4 hours)"
        echo "  30 8,20 * * *   (8:30 AM and 8:30 PM daily)"
        echo "  0 9 * * 1-5     (9 AM on weekdays only)"
        echo ""
        read -p "Enter cron schedule: " CRON_SCHEDULE
        DESCRIPTION="custom schedule: $CRON_SCHEDULE"
        ;;
    *)
        echo "Invalid option selected."
        exit 1
        ;;
esac

# Create the cron command
CRON_COMMAND="cd $SCRIPT_DIR && source $VENV_PATH && python scheduler.py >> automation_cron.log 2>&1"

# Create the full cron entry
CRON_ENTRY="$CRON_SCHEDULE $CRON_COMMAND"

echo ""
echo "Cron entry to be added:"
echo "$CRON_ENTRY"
echo ""
echo "This will run the Gmail automation checker $DESCRIPTION"
echo ""

read -p "Do you want to add this to your crontab? (y/n): " confirm

if [[ $confirm == [yY] || $confirm == [yY][eE][sS] ]]; then
    # Add to crontab
    (crontab -l 2>/dev/null; echo "$CRON_ENTRY") | crontab -
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✓ Cron job added successfully!"
        echo ""
        echo "The Gmail automation will now check for emails $DESCRIPTION"
        echo ""
        echo "To view your current cron jobs: crontab -l"
        echo "To remove this cron job: crontab -e (then delete the line)"
        echo "To view logs: tail -f $SCRIPT_DIR/automation_cron.log"
        echo ""
        echo "Note: Make sure your Flask application is running on localhost:5000"
        echo "You can start it with: cd $SCRIPT_DIR && source venv/bin/activate && python src/main.py"
    else
        echo "Error: Failed to add cron job"
        exit 1
    fi
else
    echo "Cron job not added."
    echo ""
    echo "You can manually add it later with:"
    echo "crontab -e"
    echo "Then add this line:"
    echo "$CRON_ENTRY"
fi

echo ""
echo "Setup complete!"

