# Gunicorn (the production web server on Render) reads this file automatically.
# Reading a photo resume with OCR can take a while on Render's free CPU, so allow up to 3 minutes.
timeout = 180
workers = 1
