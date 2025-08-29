#!/usr/bin/env python3
"""
OpenTelemetry Instrumented YouTube Bot Flow Example
Demonstrates trace and span instrumentation for a bot login flow
"""

import time
import random
import logging
from typing import Optional, Dict, Any
from enum import Enum

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME, SERVICE_VERSION
from opentelemetry.trace import Status, StatusCode
from opentelemetry.instrumentation.requests import RequestsInstrumentor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LoginMethod(Enum):
    OAUTH = "oauth"
    EMAIL_PASSWORD = "email_password"
    SAVED_SESSION = "saved_session"


class YouTubeBot:
    """Simulated YouTube bot with OpenTelemetry instrumentation"""
    
    def __init__(self, tracer: trace.Tracer):
        self.tracer = tracer
        self.session_token: Optional[str] = None
        self.user_id: Optional[str] = None
        self.is_authenticated = False
        
    def run_bot_flow(self, target_video_id: str, comment_text: str):
        """Main bot workflow with root span"""
        with self.tracer.start_as_current_span(
            "youtube_bot_session",
            attributes={
                "bot.version": "1.0.0",
                "bot.target_video": target_video_id,
                "bot.action": "comment"
            }
        ) as root_span:
            try:
                # Step 1: Authentication
                if not self._authenticate():
                    root_span.set_status(Status(StatusCode.ERROR, "Authentication failed"))
                    return False
                
                # Step 2: Navigate to video
                video_details = self._find_video(target_video_id)
                if not video_details:
                    root_span.set_status(Status(StatusCode.ERROR, "Video not found"))
                    return False
                
                # Step 3: Post comment
                comment_id = self._post_comment(video_details, comment_text)
                if comment_id:
                    root_span.set_attribute("comment.id", comment_id)
                    root_span.set_status(Status(StatusCode.OK))
                    return True
                else:
                    root_span.set_status(Status(StatusCode.ERROR, "Failed to post comment"))
                    return False
                    
            except Exception as e:
                root_span.record_exception(e)
                root_span.set_status(Status(StatusCode.ERROR, str(e)))
                return False
    
    def _authenticate(self) -> bool:
        """Handle authentication with multiple methods"""
        with self.tracer.start_as_current_span("authentication") as auth_span:
            # Randomly select authentication method for demonstration
            method = random.choice(list(LoginMethod))
            auth_span.set_attribute("auth.method", method.value)
            
            if method == LoginMethod.SAVED_SESSION:
                return self._try_saved_session()
            elif method == LoginMethod.OAUTH:
                return self._oauth_flow()
            else:
                return self._email_password_flow()
    
    def _try_saved_session(self) -> bool:
        """Attempt to use saved session"""
        with self.tracer.start_as_current_span("saved_session_auth") as span:
            span.set_attribute("session.exists", True)
            
            # Simulate checking saved session
            time.sleep(0.2)
            
            # 70% chance saved session is valid
            if random.random() < 0.7:
                self.session_token = "saved_token_123"
                self.user_id = "user_456"
                self.is_authenticated = True
                span.set_attribute("session.valid", True)
                span.set_status(Status(StatusCode.OK))
                logger.info("Successfully authenticated with saved session")
                return True
            else:
                span.set_attribute("session.valid", False)
                span.add_event("Session expired, falling back to OAuth")
                # Fall back to OAuth
                return self._oauth_flow()
    
    def _oauth_flow(self) -> bool:
        """Google OAuth authentication flow"""
        with self.tracer.start_as_current_span("oauth_flow") as oauth_span:
            oauth_span.set_attribute("oauth.provider", "google")
            
            # Step 1: Initialize OAuth
            with self.tracer.start_as_current_span("oauth_initialize") as init_span:
                init_span.set_attribute("oauth.client_id", "youtube_bot_client")
                time.sleep(0.3)
                auth_url = "https://accounts.google.com/oauth/authorize?client_id=xyz"
                init_span.set_attribute("oauth.auth_url", auth_url)
            
            # Step 2: User consent
            with self.tracer.start_as_current_span("oauth_user_consent") as consent_span:
                time.sleep(0.5)  # Simulate user interaction
                consent_span.set_attribute("user.consent", True)
                consent_span.add_event("User granted permissions")
            
            # Step 3: Token exchange
            with self.tracer.start_as_current_span("oauth_token_exchange") as token_span:
                time.sleep(0.4)
                self.session_token = f"oauth_token_{random.randint(1000, 9999)}"
                self.user_id = f"oauth_user_{random.randint(100, 999)}"
                token_span.set_attribute("token.type", "bearer")
                token_span.set_attribute("token.expires_in", 3600)
            
            # Step 4: Verify token
            with self.tracer.start_as_current_span("oauth_verify_token") as verify_span:
                time.sleep(0.2)
                self.is_authenticated = True
                verify_span.set_attribute("token.valid", True)
                verify_span.set_attribute("user.id", self.user_id)
            
            oauth_span.set_status(Status(StatusCode.OK))
            logger.info(f"OAuth authentication successful for user {self.user_id}")
            return True
    
    def _email_password_flow(self) -> bool:
        """Email/password authentication flow"""
        with self.tracer.start_as_current_span("email_password_flow") as flow_span:
            email = "botuser@example.com"
            flow_span.set_attribute("auth.email", email)
            
            # Step 1: Submit credentials
            with self.tracer.start_as_current_span("submit_credentials") as cred_span:
                cred_span.set_attribute("credentials.email", email)
                time.sleep(0.3)
                
                # Simulate credential validation
                with self.tracer.start_as_current_span("validate_credentials"):
                    time.sleep(0.4)
                    # 80% chance credentials are valid
                    if random.random() > 0.8:
                        cred_span.set_status(Status(StatusCode.ERROR, "Invalid credentials"))
                        return False
            
            # Step 2: Handle 2FA (50% chance)
            if random.random() < 0.5:
                if not self._handle_2fa():
                    flow_span.set_status(Status(StatusCode.ERROR, "2FA failed"))
                    return False
            
            # Step 3: Create session
            with self.tracer.start_as_current_span("create_session") as session_span:
                time.sleep(0.2)
                self.session_token = f"email_token_{random.randint(1000, 9999)}"
                self.user_id = f"email_user_{random.randint(100, 999)}"
                self.is_authenticated = True
                session_span.set_attribute("session.created", True)
                session_span.set_attribute("user.id", self.user_id)
            
            flow_span.set_status(Status(StatusCode.OK))
            logger.info(f"Email/password authentication successful for {email}")
            return True
    
    def _handle_2fa(self) -> bool:
        """Handle two-factor authentication"""
        with self.tracer.start_as_current_span("two_factor_auth") as tfa_span:
            method = random.choice(["sms", "authenticator", "email"])
            tfa_span.set_attribute("2fa.method", method)
            
            # Step 1: Send 2FA code
            with self.tracer.start_as_current_span(f"send_2fa_{method}") as send_span:
                time.sleep(0.3)
                code = str(random.randint(100000, 999999))
                send_span.set_attribute("2fa.code_sent", True)
                send_span.add_event(f"2FA code sent via {method}")
            
            # Step 2: Verify 2FA code
            with self.tracer.start_as_current_span("verify_2fa_code") as verify_span:
                time.sleep(0.5)  # Simulate user entering code
                # 90% success rate for 2FA
                if random.random() < 0.9:
                    verify_span.set_attribute("2fa.verified", True)
                    tfa_span.set_status(Status(StatusCode.OK))
                    logger.info(f"2FA verification successful via {method}")
                    return True
                else:
                    verify_span.set_attribute("2fa.verified", False)
                    tfa_span.set_status(Status(StatusCode.ERROR, "Invalid 2FA code"))
                    return False
    
    def _find_video(self, video_id: str) -> Optional[Dict[str, Any]]:
        """Find and navigate to target video"""
        with self.tracer.start_as_current_span("find_video") as find_span:
            find_span.set_attribute("video.target_id", video_id)
            
            # Step 1: Search for video
            with self.tracer.start_as_current_span("search_video") as search_span:
                search_span.set_attribute("search.query", video_id)
                time.sleep(0.4)
                
                # Simulate search results
                with self.tracer.start_as_current_span("parse_search_results"):
                    time.sleep(0.2)
                    results_count = random.randint(1, 10)
                    search_span.set_attribute("search.results_count", results_count)
            
            # Step 2: Load video page
            with self.tracer.start_as_current_span("load_video_page") as load_span:
                load_span.set_attribute("video.id", video_id)
                time.sleep(0.6)
                
                # Simulate video metadata
                video_details = {
                    "id": video_id,
                    "title": f"Sample Video {video_id}",
                    "channel": f"Channel_{random.randint(1, 100)}",
                    "views": random.randint(1000, 1000000),
                    "likes": random.randint(100, 10000),
                    "comments_enabled": random.random() < 0.9
                }
                
                for key, value in video_details.items():
                    load_span.set_attribute(f"video.{key}", value)
                
                if not video_details["comments_enabled"]:
                    load_span.set_status(Status(StatusCode.ERROR, "Comments disabled"))
                    return None
            
            # Step 3: Wait for page elements
            with self.tracer.start_as_current_span("wait_for_elements"):
                time.sleep(0.3)
                find_span.add_event("Video page fully loaded")
            
            find_span.set_status(Status(StatusCode.OK))
            logger.info(f"Found video: {video_details['title']}")
            return video_details
    
    def _post_comment(self, video_details: Dict[str, Any], comment_text: str) -> Optional[str]:
        """Post comment on video"""
        with self.tracer.start_as_current_span("post_comment") as comment_span:
            comment_span.set_attribute("video.id", video_details["id"])
            comment_span.set_attribute("comment.length", len(comment_text))
            
            # Step 1: Scroll to comment section
            with self.tracer.start_as_current_span("scroll_to_comments"):
                time.sleep(0.3)
                comment_span.add_event("Scrolled to comment section")
            
            # Step 2: Click comment input
            with self.tracer.start_as_current_span("click_comment_input"):
                time.sleep(0.2)
                comment_span.add_event("Comment input focused")
            
            # Step 3: Type comment
            with self.tracer.start_as_current_span("type_comment") as type_span:
                # Simulate typing with character rate
                chars_per_second = 10
                typing_time = len(comment_text) / chars_per_second
                type_span.set_attribute("typing.duration", typing_time)
                type_span.set_attribute("typing.chars_per_second", chars_per_second)
                time.sleep(typing_time)
            
            # Step 4: Submit comment
            with self.tracer.start_as_current_span("submit_comment") as submit_span:
                time.sleep(0.5)
                
                # 95% success rate
                if random.random() < 0.95:
                    comment_id = f"comment_{random.randint(10000, 99999)}"
                    submit_span.set_attribute("comment.id", comment_id)
                    submit_span.set_attribute("comment.status", "published")
                    comment_span.set_status(Status(StatusCode.OK))
                    logger.info(f"Successfully posted comment: {comment_id}")
                    return comment_id
                else:
                    submit_span.set_status(Status(StatusCode.ERROR, "Failed to post"))
                    comment_span.set_status(Status(StatusCode.ERROR, "Comment submission failed"))
                    return None


def setup_otel():
    """Configure OpenTelemetry with Jaeger exporter"""
    # Create resource identifying the service
    resource = Resource.create({
        SERVICE_NAME: "youtube-bot",
        SERVICE_VERSION: "1.0.0",
        "deployment.environment": "development",
        "bot.type": "youtube_commenter"
    })
    
    # Configure tracer provider
    provider = TracerProvider(resource=resource)
    
    # Configure OTLP exporter for Jaeger
    otlp_exporter = OTLPSpanExporter(
        endpoint="localhost:4317",
        insecure=True
    )
    
    # Add batch processor for better performance
    span_processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(span_processor)
    
    # Set as global tracer provider
    trace.set_tracer_provider(provider)
    
    # Optionally instrument requests library
    RequestsInstrumentor().instrument()
    
    return trace.get_tracer(__name__)


def main():
    """Main execution"""
    # Setup OpenTelemetry
    tracer = setup_otel()
    logger.info("OpenTelemetry configured with Jaeger exporter")
    
    # Create bot instance
    bot = YouTubeBot(tracer)
    
    # Simulate multiple bot runs
    video_ids = ["dQw4w9WgXcQ", "jNQXAC9IVRw", "kJQP7kiw5Fk"]
    comments = [
        "Great video! Really helpful content.",
        "Thanks for sharing this amazing tutorial!",
        "This is exactly what I was looking for!"
    ]
    
    for i, (video_id, comment) in enumerate(zip(video_ids, comments), 1):
        logger.info(f"\n--- Bot Run {i} ---")
        success = bot.run_bot_flow(video_id, comment)
        if success:
            logger.info(f"✓ Bot run {i} completed successfully")
        else:
            logger.error(f"✗ Bot run {i} failed")
        
        # Wait between runs
        if i < len(video_ids):
            time.sleep(2)
    
    logger.info("\nAll bot runs completed. Check Jaeger UI at http://localhost:16686")
    
    # Give time for spans to be exported
    time.sleep(5)


if __name__ == "__main__":
    main()