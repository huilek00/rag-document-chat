# scripts/ssl-setup.sh - SSL Certificate Setup
#!/bin/bash

set -e

echo "🔐 SSL Certificate Setup"
echo "======================="

SSL_DIR="ssl"
mkdir -p "$SSL_DIR"

# Check if certificates already exist
if [ -f "$SSL_DIR/cert.pem" ] && [ -f "$SSL_DIR/key.pem" ]; then
    echo "✅ SSL certificates already exist"
    exit 0
fi

echo "🔧 Generating self-signed SSL certificate..."
echo "Note: For production, use certificates from a CA like Let's Encrypt"

# Generate private key
openssl genrsa -out "$SSL_DIR/key.pem" 2048

# Generate certificate
openssl req -new -x509 -key "$SSL_DIR/key.pem" -out "$SSL_DIR/cert.pem" -days 365 \
    -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

echo "✅ SSL certificates generated"
echo "📄 Certificate: $SSL_DIR/cert.pem"
echo "🔑 Private key: $SSL_DIR/key.pem"
echo ""
echo "⚠️  For production deployment:"
echo "1. Replace with certificates from a trusted CA"
echo "2. Update domain name in certificate"
echo "3. Set up automatic renewal"