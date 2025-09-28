from pydantic import BaseModel
from typing import Optional

class SignatureSubmission(BaseModel):
    signature_image: Optional[str] = None  # base64 data URL (PNG)
    typed_name: Optional[str] = None
    use_pades: bool = False
