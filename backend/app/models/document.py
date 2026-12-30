from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone

class DocumentMetadata(BaseModel):
    id: str = Field(description="Unique document ID")
    filename: str = Field(description="Original filename or title")
    file_type: str = Field(description="pdf, docx, txt, or web")
    file_size_bytes: int = Field(default=0, description="Size in bytes")
    uploaded_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    word_count: int = Field(default=0)
    char_count: int = Field(default=0)
    source: str = Field(default="upload", description="upload, manual_paste, or browser_extension")

class RawTextInput(BaseModel):
    title: Optional[str] = Field(default="Pasted Document", description="Document title")
    text: str = Field(min_length=10, description="Document body text")
    document_type: Optional[str] = Field(default="contract", description="Type: contract, employment, tos, privacy_policy")

class WebpageAnalyzeInput(BaseModel):
    url: Optional[str] = Field(default="", description="Webpage URL")
    title: Optional[str] = Field(default="Webpage Policy", description="Page title")
    page_text: str = Field(min_length=10, description="Scraped or extracted page text")
    selected_text: Optional[str] = Field(default=None, description="Optional highlighted text")
