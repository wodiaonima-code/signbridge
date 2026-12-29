# SignBridge — Sign to Text

Paste a link to a sign language video, get large readable text you can show or copy.
Built for Deaf people at a clinic, a service counter, or anywhere typing back and forth is too slow.

## Run it
```bash
SIGN_SPEAK_API_KEY=s8k_sk_your_key python3 app.py
# open http://localhost:8000
```
No dependencies — Python 3 standard library only.

## How it uses the Sign-Speak API
- `POST /v1/sign/translations` with model `iris.5.glance` and `input.url`
- Polls `GET /v1/sign/translations/{id}` until `status` is `completed`
- Shows `text` in large type with a one-tap copy button

Built for the Sign-Speak IRIS 5 Hackathon (Dec 2026).
