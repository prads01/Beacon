"""
Test GitHub OAuth flow with actual code.

Usage:
1. Go to http://localhost:3000/login
2. Click "Sign in with GitHub"
3. After redirecting back, copy the 'code' from the URL
4. Run: python test_github_oauth.py <code>
"""

import asyncio
import sys
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

async def test_github_oauth(code: str):
    print("="*60)
    print("Testing GitHub OAuth Code Exchange")
    print("="*60)

    client_id = os.getenv('GITHUB_CLIENT_ID')
    client_secret = os.getenv('GITHUB_CLIENT_SECRET')
    redirect_uri = os.getenv('GITHUB_REDIRECT_URI', 'http://localhost:3000/auth/callback')

    print(f"\nConfiguration:")
    print(f"  Client ID: {client_id}")
    print(f"  Client Secret: {client_secret[:10]}...")
    print(f"  Redirect URI: {redirect_uri}")
    print(f"  Code (first 10 chars): {code[:10]}...")

    url = 'https://github.com/login/oauth/access_token'
    data = {
        'client_id': client_id,
        'client_secret': client_secret,
        'code': code,
        'redirect_uri': redirect_uri,
    }
    headers = {'Accept': 'application/json'}

    print(f"\nSending request to: {url}")
    print(f"Request data: {{'client_id': '{client_id}', 'code': '{code[:10]}...', 'redirect_uri': '{redirect_uri}'}}")

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, data=data, headers=headers, timeout=10.0)

            print(f"\n{'='*60}")
            print(f"Response Status: {response.status_code}")
            print(f"{'='*60}")
            print(f"\nResponse Body:")
            print(response.text)

            if response.status_code == 200:
                result = response.json()
                print(f"\nParsed JSON:")
                for key, value in result.items():
                    if key == 'access_token':
                        print(f"  {key}: {value[:20]}... (truncated)")
                    else:
                        print(f"  {key}: {value}")

                if 'error' in result:
                    print(f"\n❌ ERROR: {result.get('error')}")
                    print(f"Description: {result.get('error_description')}")
                    print(f"\nPossible causes:")
                    if result.get('error') == 'bad_verification_code':
                        print("  - Code has already been used (codes are single-use)")
                        print("  - Code has expired (codes expire after 10 minutes)")
                        print("  - Code is invalid")
                    elif result.get('error') == 'redirect_uri_mismatch':
                        print("  - The redirect_uri doesn't match the one registered in GitHub OAuth app")
                        print(f"  - Check: https://github.com/settings/developers")
                        print(f"  - Should be exactly: {redirect_uri}")
                else:
                    print(f"\n✅ SUCCESS! Access token received")
            else:
                print(f"\n❌ HTTP ERROR: {response.status_code}")
                print(f"This shouldn't happen - GitHub usually returns 200 even for errors")

        except Exception as e:
            print(f"\n❌ EXCEPTION: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        print("\nPlease provide the OAuth code as argument")
        print("Example: python test_github_oauth.py abc123def456")
        sys.exit(1)

    code = sys.argv[1]
    asyncio.run(test_github_oauth(code))
