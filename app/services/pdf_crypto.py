# Minimal placeholder for PAdES. Wire pyHanko if a valid PFX is provided.
from app.config import settings
import shutil

def sign_pades(input_pdf: str, output_pdf: str, field: dict, signer_name: str, appearance_img: str | None = None):
    if not settings.PFX_PATH:
        raise RuntimeError("PAdES not configured: provide PFX_PATH and PFX_PASSWORD in .env")
    # TODO: implement pyHanko signing with visible appearance within field rect.
    # For now, simply copy input -> output as a placeholder.
    shutil.copyfile(input_pdf, output_pdf)
    return output_pdf
