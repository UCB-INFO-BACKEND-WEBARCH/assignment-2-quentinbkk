import unittest                                                                         
import json                                                                             
from app import create_app, db


class TestAPI(unittest.TestCase):                                                       

    def setUp(self):                                                                    
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
        self.client = self.app.test_client()                                            
        with self.app.app_context():
            db.create_all()                                                             
                
    def tearDown(self):                                                                 
        with self.app.app_context():
            db.drop_all()                                                               
                
    # --- Task tests ---                                                                
    def test_get_tasks_empty(self):
        res = self.client.get("/tasks")                                                 
        self.assertEqual(res.status_code, 200)
        self.assertEqual(json.loads(res.data), {"tasks": []})
                                                                                        
    def test_create_task(self):                                                                                                                                
        res = self.client.post("/tasks", json={"title": "My Task"})
        self.assertEqual(res.status_code, 201)                                                                                                                 
        data = json.loads(res.data)                                                                                                                            
        self.assertEqual(data["task"]["title"], "My Task")
        self.assertIn("notification_queued", data)        

    def test_create_task_missing_title(self):                                           
        res = self.client.post("/tasks", json={})
        self.assertEqual(res.status_code, 400) 

    # Category Tests
    def test_create_category(self):                                                                                                                            
        res = self.client.post("/categories", json={"name": "Work", "color": "#FF5733"})                                                                       
        self.assertEqual(res.status_code, 201)
        data = json.loads(res.data)                                                                                                                            
        self.assertEqual(data["name"], "Work")                                                                                                                 

    def test_create_category_invalid_color(self):                                                                                                              
        res = self.client.post("/categories", json={"name": "Test", "color": "red"})
        self.assertEqual(res.status_code, 400)                                                                                                                 

    def test_create_category_duplicate_name(self):                                                                                                             
        self.client.post("/categories", json={"name": "Work"})
        res = self.client.post("/categories", json={"name": "Work"})                                                                                           
        self.assertEqual(res.status_code, 400)

                                                                                        
if __name__ == "__main__":
    unittest.main()       