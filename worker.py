import redis                                                                                                                                               
from rq import Worker, Queue
import os                                                                                                                                                  
                
# Connect to Redis and start listening for jobs on the default queue                                                                                       
redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379")
conn = redis.from_url(redis_url)                                                                                                                           
                
if __name__ == "__main__":                                                                                                                                 
    q = Queue(connection=conn)
    worker = Worker([q], connection=conn)                                                                                                                  
    worker.work()