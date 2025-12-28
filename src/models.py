from typing import List, Optional, Literal
from pydantic import BaseModel, Field

class IncidentRequest(BaseModel):
    """Raw request from the user."""
    text: str = Field(..., description="Free text description of the issue")
    image_paths: List[str] = Field(default_factory=list, description="List of file paths to attached images")
    video_paths: List[str] = Field(default_factory=list, description="List of file paths to attached videos")
    user_id: str = Field(..., description="ID or email of the requesting user")
    user_role: Optional[str] = Field(None, description="Role of the user (e.g., admin, customer)")
    timestamp: str = Field(..., description="ISO 8601 timestamp of the request")

class IncidentAnalysis(BaseModel):
    """Intermediate analysis by the AI."""
    summary: str = Field(..., description="Concise summary of what was detected")
    incident_type: Literal["bug", "outage", "performance", "security", "access", "operational_question", "other"] = Field(..., description="Classified type of incident")
    domain: Optional[str] = Field(None, description="Affected domain (e.g., frontend, payment-service)")
    priority: Literal["P1", "P2", "P3", "P4", "P5"] = Field(..., description="Assigned priority level")
    priority_reasoning: str = Field(..., description="Explanation for the assigned priority")
    impact_analysis: str = Field(..., description="Assessment of technical and business impact")
    missing_info: List[str] = Field(default_factory=list, description="List of missing details required to proceed")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in the analysis (0-1)")

class OpsGeniePayload(BaseModel):
    """Structured payload for OpsGenie API."""
    message: str = Field(..., description="Title of the alert (max 130 chars)")
    description: str = Field(..., description="Detailed description including analysis")
    priority: str = Field(..., description="OpsGenie priority (P1-P5)")
    alias: Optional[str] = Field(None, description="Unique identifier for deduplication")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    entity: Optional[str] = Field(None, description="Affected system/service")
    source: str = Field("SupportAgentAI", description="Source of the alert")
    user: str = Field(..., description="User who owner/requested this")
