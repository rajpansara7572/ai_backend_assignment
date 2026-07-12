# Initialize git repository
git init

# 1. Initial project setup
git add .gitignore requirements.txt app\__init__.py tests\__init__.py .env app\api\__init__.py app\api\endpoints\__init__.py app\core\__init__.py app\crud\__init__.py app\schemas\__init__.py app\db\__init__.py
git commit -m "Initial project setup"

# 2. Configure database
git add app\db\database.py
git commit -m "Configure database"

# 3. Add SQLAlchemy models
git add app\models\models.py app\models\__init__.py
git commit -m "Add SQLAlchemy models"

# 4. Implement markdown parser
git add app\services\markdown_parser.py
git commit -m "Implement markdown parser"

# 5. Save parsed tree to SQLite
git add app\services\document_service.py
git commit -m "Save parsed tree to SQLite"

# 6. Add document browsing APIs
git add app\api\dependencies.py app\main.py
git commit -m "Add document browsing APIs"

# 7. Implement search endpoint
git add app\api\endpoints\documents.py
git commit -m "Implement search endpoint"

# 8. Add selection APIs
git add app\api\endpoints\selections.py app\schemas\schemas.py
git commit -m "Add selection APIs"

# 9. Integrate Gemini
git add app\services\gemini_service.py app\core\config.py app\services\prompt_service.py app\services\__init__.py
git commit -m "Integrate Gemini"

# 10. Store generated output in TinyDB
git add app\db\nosql.py app\db\__init__.py
git commit -m "Store generated output in TinyDB"

# 11. Add retrieval APIs
git add app\api\endpoints\testcases.py
git commit -m "Add retrieval APIs"

# 12. Improve validation and logging
git add app\core\logging_config.py
git commit -m "Improve validation and logging"

# 13. Write tests
git add tests\
git commit -m "Write tests"

# 14. Add README and approach document
git add README.md APPROACH.md
git commit -m "Add README and approach document"

# 15. Final cleanup
git add .
git commit -m "Final cleanup"

Write-Host "Git history successfully generated!"
