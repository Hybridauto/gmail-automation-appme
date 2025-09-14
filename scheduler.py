#!/usr/bin/env python3
"""
Gmail Automation Scheduler

This script can be run periodically to check for new emails and generate responses.
It can be used with cron jobs or other scheduling systems.
"""

import os
import sys
import requests
import logging
import time
from datetime import datetime

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def setup_logging():
    """Set up logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('automation_scheduler.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def check_emails_endpoint(base_url='http://localhost:5000'):
    """Call the check emails endpoint"""
    try:
        response = requests.post(f'{base_url}/api/automation/check-emails', timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to call check emails endpoint: {str(e)}")

def get_pending_count(base_url='http://localhost:5000'):
    """Get the count of pending emails"""
    try:
        response = requests.get(f'{base_url}/api/automation/pending-emails', timeout=30)
        response.raise_for_status()
        data = response.json()
        if data.get('success'):
            return len(data.get('pending_emails', []))
        return 0
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to get pending emails: {str(e)}")

def main():
    """Main scheduler function"""
    logger = setup_logging()
    
    logger.info("Starting Gmail automation scheduler")
    
    try:
        # Check for new emails
        logger.info("Checking for new emails...")
        result = check_emails_endpoint()
        
        if result.get('success'):
            processed_count = result.get('processed_count', 0)
            logger.info(f"Successfully processed {processed_count} new emails")
            
            if processed_count > 0:
                # Get pending count
                pending_count = get_pending_count()
                logger.info(f"Total pending emails awaiting review: {pending_count}")
                
                # You could add notification logic here
                # For example, send a notification to the user about pending emails
                
        else:
            error_msg = result.get('error', 'Unknown error')
            logger.error(f"Failed to check emails: {error_msg}")
            
    except Exception as e:
        logger.error(f"Scheduler error: {str(e)}")
        sys.exit(1)
    
    logger.info("Gmail automation scheduler completed successfully")

if __name__ == '__main__':
    main()

