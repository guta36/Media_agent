#!/usr/bin/env python3
"""
Setup script for Crossmint integration with Coral Media Agents
"""

import os
import shutil

def setup_crossmint_env():
    """Setup environment with Crossmint API key"""
    
    # Your provided Crossmint API key
    crossmint_api_key = "c2tfcHJvZHVjdGlvbl81ajJNS3IzWDk5U3lwSHJoWEtuU21meFBUMXlBc3E5R0JQaGh5aHlLdUNMYmZiSEdEVmV2clJSakc4VWFrdnhiQ1lCajVxNWpjbW9NSjIzNVQ1Z2drWng5a2tiQTlLczM0bURxMkhxbzFYWGZQNEFHbmZVYW9BR29hUnFwam0yTHRmenFkVHF3SmFVR3pZbzZtWUxYZnVFbkFNOWJwcEZEQk5mQUdpamhCNDFidzlFMTRydGE3RUdIYkFNdXQ5YXlTNHRORE56ZnI0UTRQcjRuejFFYlBaTVAK"
    
    # Check if .env file exists
    env_file = '.env'
    env_example_file = '.env.example'
    
    if not os.path.exists(env_file):
        if os.path.exists(env_example_file):
            # Copy .env.example to .env
            shutil.copy(env_example_file, env_file)
            print(f"✅ Created {env_file} from {env_example_file}")
        else:
            print(f"❌ {env_example_file} not found")
            return False
    
    # Read current .env content
    with open(env_file, 'r') as f:
        content = f.read()
    
    # Update Crossmint API key
    lines = content.split('\n')
    updated_lines = []
    crossmint_key_updated = False
    
    for line in lines:
        if line.startswith('CROSSMINT_API_KEY='):
            updated_lines.append(f'CROSSMINT_API_KEY={crossmint_api_key}')
            crossmint_key_updated = True
            print("✅ Updated CROSSMINT_API_KEY in .env")
        elif line.startswith('CROSSMINT_ENVIRONMENT='):
            updated_lines.append('CROSSMINT_ENVIRONMENT=production')
            print("✅ Set CROSSMINT_ENVIRONMENT to production")
        else:
            updated_lines.append(line)
    
    # Add Crossmint key if it wasn't found
    if not crossmint_key_updated:
        updated_lines.extend([
            '',
            '# Crossmint (Added by setup script)',
            f'CROSSMINT_API_KEY={crossmint_api_key}',
            'CROSSMINT_ENVIRONMENT=production'
        ])
        print("✅ Added CROSSMINT_API_KEY to .env")
    
    # Write updated content
    with open(env_file, 'w') as f:
        f.write('\n'.join(updated_lines))
    
    print(f"\n🎉 Crossmint integration setup complete!")
    print(f"📝 Environment file: {env_file}")
    print(f"🔑 API Key configured: {crossmint_api_key[:20]}...")
    print(f"🌍 Environment: production")
    
    print(f"\n🚀 Next steps:")
    print(f"1. Add your OpenAI API key to {env_file}")
    print(f"2. (Optional) Add Twitter API credentials")
    print(f"3. Run: docker-compose up -d")
    print(f"4. Test: docker-compose exec client python app.py interactive")
    
    return True

if __name__ == "__main__":
    print("🌊 Coral Media Agents - Crossmint Setup")
    print("=" * 50)
    
    success = setup_crossmint_env()
    
    if success:
        print("\n✅ Setup completed successfully!")
    else:
        print("\n❌ Setup failed!")
