#!/usr/bin/env node

/**
 * Test script to verify frontend-backend connection
 * Run with: node test-connection.js
 */

const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function testConnection() {
  console.log('🔍 Testing Beacon Frontend-Backend Connection...\n');

  // Test 1: Health Check
  console.log('Test 1: Health Check');
  try {
    const response = await fetch(`${BACKEND_URL}/health`);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    console.log('✅ Backend is healthy:', data);
  } catch (error) {
    console.log('❌ Health check failed:', error.message);
    console.log('\n⚠️  Make sure the backend is running on', BACKEND_URL);
    process.exit(1);
  }

  // Test 2: Root Endpoint
  console.log('\nTest 2: Root Endpoint');
  try {
    const response = await fetch(`${BACKEND_URL}/`);
    const data = await response.json();
    console.log('✅ Root endpoint:', data);
  } catch (error) {
    console.log('❌ Root endpoint failed:', error.message);
  }

  // Test 3: CORS Check
  console.log('\nTest 3: CORS Configuration');
  try {
    const response = await fetch(`${BACKEND_URL}/health`, {
      method: 'OPTIONS',
    });
    const corsHeaders = {
      'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
      'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
      'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers'),
    };
    console.log('✅ CORS headers:', corsHeaders);
  } catch (error) {
    console.log('❌ CORS check failed:', error.message);
  }

  console.log('\n✨ Connection test complete!');
  console.log('\n📝 Next steps:');
  console.log('   1. Make sure you have configured backend/.env with your API keys');
  console.log('   2. Start the development environment with: ./start-dev.sh');
  console.log('   3. Visit http://localhost:3000 to see the frontend');
}

testConnection().catch(console.error);
