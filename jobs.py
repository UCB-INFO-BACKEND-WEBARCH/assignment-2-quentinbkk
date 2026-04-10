import time                                                                             
import logging                                                                          

logger = logging.getLogger(__name__)

def send_due_date_notification(task_id, task_title):                                    
    # Simulate notification delay
    time.sleep(5)                                                                       
    logger.info(f"Reminder: Task '{task_title}' is due soon!")
