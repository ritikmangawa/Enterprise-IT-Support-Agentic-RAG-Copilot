import logging

def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )







# 1. Why core/ folder?
# It holds shared helper files used across the whole project (like settings and logs), 
# separate from main features like RAG, API routes, or services. 
# It keeps the code clean and organized.

# 2. What is config.py?
# Meaning: Central settings file.

# Why we use it: Loads API keys and project settings (like model name, Pinecone index, 
# top-k) from .env in one place so we don't repeat os.getenv() everywhere.
#  Using pydantic-settings also checks that values are valid, and @lru_cache loads 
# them once instead of reading .env repeatedly.

# 3. What is logging.py?
# Meaning: App-wide log setup.

# Why we use it: Instead of using print(), it prints clean logs with time,
#  log level (INFO/ERROR), and file name. This makes debugging much easier
#  in real projects and cloud deployments.

# 4. What is __init__.py?
# Meaning: Package marker file.

# Why we use it: Tells Python to treat a folder as a package so you can do clean imports
#  like from app.core.config import get_settings.

# Quick 1-Line Interview Summary
# "I put shared setup like environment config and logging in core/ so every module
#  uses one clean, centralized foundation, and __init__.py lets Python import across
#  folders cleanly."