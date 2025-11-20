from dotenv import load_dotenv
import os
import cloudinary

load_dotenv()

cloudinary.config(
    cloudinary_url=os.getenv("CLOUDINARY_URL"),
    secure=True
)