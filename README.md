# OpenTelemetry YouTube Bot Sample

This sample demonstrates OpenTelemetry trace and span instrumentation for a simulated YouTube bot login and interaction flow.

## Architecture

The bot simulates a complete workflow including:
- Multiple authentication methods (OAuth, Email/Password, Saved Session)
- Two-factor authentication handling
- Video search and navigation
- Comment posting

Each operation is instrumented with OpenTelemetry spans showing the hierarchical relationship between operations.

## Setup

### 1. Start Jaeger

Start Jaeger using Docker Compose:

```bash
docker-compose up -d
```

This starts Jaeger All-in-One with:
- UI available at http://localhost:16686
- OTLP gRPC receiver on port 4317
- OTLP HTTP receiver on port 4318

### 2. Install Python Dependencies

Create a virtual environment and install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the Bot

Execute the bot simulation:

```bash
python youtube_bot_otel.py
```

The bot will:
1. Initialize OpenTelemetry with Jaeger exporter
2. Run 3 simulated bot sessions with different videos
3. Each session randomly selects authentication methods
4. Generate realistic timing and occasional failures

### 4. View Traces in Jaeger

1. Open Jaeger UI: http://localhost:16686
2. Select service: "youtube-bot"
3. Click "Find Traces"
4. Explore the trace waterfall view

## Trace Structure

```
youtube_bot_session (root span)
├── authentication
│   ├── saved_session_auth (or)
│   ├── oauth_flow
│   │   ├── oauth_initialize
│   │   ├── oauth_user_consent
│   │   ├── oauth_token_exchange
│   │   └── oauth_verify_token
│   └── email_password_flow
│       ├── submit_credentials
│       │   └── validate_credentials
│       ├── two_factor_auth (optional)
│       │   ├── send_2fa_[method]
│       │   └── verify_2fa_code
│       └── create_session
├── find_video
│   ├── search_video
│   │   └── parse_search_results
│   ├── load_video_page
│   └── wait_for_elements
└── post_comment
    ├── scroll_to_comments
    ├── click_comment_input
    ├── type_comment
    └── submit_comment
```

## Key Features Demonstrated

1. **Hierarchical Spans**: Parent-child relationships between operations
2. **Span Attributes**: Contextual data like user IDs, video details, auth methods
3. **Span Events**: Important milestones within operations
4. **Error Handling**: Proper status codes and exception recording
5. **Realistic Timing**: Simulated delays for network calls and user interactions
6. **Multiple Auth Flows**: Different authentication paths with varying complexity

## Span Attributes

Common attributes added to spans:
- `bot.version`: Bot version
- `auth.method`: Authentication method used
- `user.id`: Authenticated user identifier
- `video.id`: Target video identifier
- `comment.id`: Posted comment ID
- `2fa.method`: Two-factor authentication method
- Various operation-specific attributes

## Customization

Modify the bot behavior:
- Adjust timing in `time.sleep()` calls
- Change success rates in random conditions
- Add more authentication methods
- Extend with additional YouTube operations

## Troubleshooting

If traces don't appear in Jaeger:
1. Ensure Jaeger is running: `docker-compose ps`
2. Check bot logs for connection errors
3. Verify OTLP endpoint is accessible on port 4317
4. Wait a few seconds for span export (batch processor delay)

## Cleanup

Stop Jaeger:
```bash
docker-compose down
```

Remove virtual environment:
```bash
deactivate
rm -rf venv
```