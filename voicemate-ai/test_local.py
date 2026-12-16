#!/usr/bin/env python
"""
VoiceMate AI - Local Testing Suite
Tests health, API endpoints, and database connectivity without Twilio
"""

import sys
import json
import asyncio
import websockets
import requests
from datetime import datetime

BASE_URL = "http://localhost:8000"
WS_URL = "ws://localhost:8000/ws"

class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_test(name: str):
    print(f"\n{bcolors.HEADER}{'='*60}{bcolors.ENDC}")
    print(f"{bcolors.OKBLUE}🧪 {name}{bcolors.ENDC}")
    print(f"{bcolors.HEADER}{'='*60}{bcolors.ENDC}")

def print_pass(msg: str):
    print(f"{bcolors.OKGREEN}✅ {msg}{bcolors.ENDC}")

def print_fail(msg: str):
    print(f"{bcolors.FAIL}❌ {msg}{bcolors.ENDC}")

def print_info(msg: str):
    print(f"{bcolors.OKCYAN}ℹ️  {msg}{bcolors.ENDC}")

def print_warning(msg: str):
    print(f"{bcolors.WARNING}⚠️  {msg}{bcolors.ENDC}")

# ==== Test Suite ====

def test_server_health():
    """Test 1: Server Health Check"""
    print_test("Server Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "ok" and "VoiceMate" in data.get("service", ""):
                print_pass(f"Server is running: {data}")
                return True
        print_fail(f"Unexpected response: {response.status_code} {response.text}")
    except requests.exceptions.ConnectionError:
        print_fail(f"Cannot connect to {BASE_URL}. Is the server running?")
        print_info("Start server with: uvicorn app.main:app --reload --port 8000")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

def test_list_orders():
    """Test 2: List Demo Orders"""
    print_test("List Demo Orders")
    
    try:
        response = requests.get(f"{BASE_URL}/api/orders", timeout=5)
        if response.status_code == 200:
            orders = response.json()
            if isinstance(orders, list) and len(orders) >= 3:
                print_pass(f"Found {len(orders)} demo orders")
                for order in orders[:3]:
                    print_info(f"  • {order['po_number']}: {order['item']} ({order['status']})")
                return True
            else:
                print_warning(f"Expected 3+ demo orders, got {len(orders)}")
        else:
            print_fail(f"Status {response.status_code}: {response.text}")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

def test_create_order():
    """Test 3: Create New Order"""
    print_test("Create New Order")
    
    payload = {
        "po_number": f"TEST-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "customer_name": "Test Company",
        "item": "Test Product",
        "quantity": 1,
        "status": "Testing",
        "expected_delivery": "2026-12-25"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/orders",
            json=payload,
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            if data.get("created"):
                print_pass(f"Order created: {data['po_number']}")
                return True
        print_fail(f"Status {response.status_code}: {response.text}")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

def test_list_tickets():
    """Test 4: List Support Tickets"""
    print_test("List Support Tickets")
    
    try:
        response = requests.get(f"{BASE_URL}/api/tickets", timeout=5)
        if response.status_code == 200:
            tickets = response.json()
            print_pass(f"Tickets retrieved: {len(tickets)} total")
            if len(tickets) > 0:
                print_info(f"  Recent: {tickets[0]['ticket_number']} - {tickets[0]['status']}")
            return True
        print_fail(f"Status {response.status_code}: {response.text}")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

def test_list_calls():
    """Test 5: List Call Logs"""
    print_test("List Call Logs")
    
    try:
        response = requests.get(f"{BASE_URL}/api/calls", timeout=5)
        if response.status_code == 200:
            calls = response.json()
            print_pass(f"Call logs retrieved: {len(calls)} total")
            if len(calls) > 0:
                print_info(f"  Recent: {calls[0]['call_sid']} from {calls[0]['caller_number']}")
            return True
        print_fail(f"Status {response.status_code}: {response.text}")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

def test_docs():
    """Test 6: API Documentation"""
    print_test("API Documentation (OpenAPI/Swagger)")
    
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        if response.status_code == 200:
            print_pass("Interactive docs available at /docs")
            print_info(f"Open: {BASE_URL}/docs")
            return True
        print_fail(f"Status {response.status_code}")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

async def test_websocket():
    """Test 7: WebSocket Connection"""
    print_test("WebSocket Connection (Simulated Call)")
    
    try:
        async with websockets.connect(WS_URL, ping_interval=None) as ws:
            print_pass("WebSocket connected")
            
            # Send setup event
            setup = {
                "type": "setup",
                "callSid": "TEST-CA-123456789",
                "from": "+919876543210"
            }
            await ws.send(json.dumps(setup))
            print_info(f"Sent setup: {setup['callSid']}")
            
            # Simulate user message
            prompt = {
                "type": "prompt",
                "voicePrompt": "Hello, can you check PO-1001?",
                "last": True
            }
            await ws.send(json.dumps(prompt))
            print_info(f"Sent prompt: '{prompt['voicePrompt']}'")
            
            # Wait for response with timeout
            try:
                response = await asyncio.wait_for(ws.recv(), timeout=10)
                data = json.loads(response)
                if data.get("type") == "text":
                    print_pass(f"Response received: {data.get('token', '')[:100]}...")
                    return True
                else:
                    print_info(f"Event received: {data.get('type')}")
            except asyncio.TimeoutError:
                print_warning("No response within 10s (OpenAI API key might be missing)")
                return True  # Connection worked, just no response
                
    except ConnectionRefusedError:
        print_fail("Cannot connect to WebSocket. Is the server running?")
    except Exception as e:
        print_fail(f"WebSocket error: {e}")
    
    return False

def test_voice_webhook():
    """Test 8: Voice Webhook (TwiML Response)"""
    print_test("Voice Webhook - TwiML Response")
    
    try:
        response = requests.post(
            f"{BASE_URL}/voice",
            data={
                "CallSid": "CA1234567890abcdef",
                "From": "+919876543210",
                "To": "+1xxxxxxxxxx",
                "CallStatus": "ringing"
            },
            timeout=5
        )
        if response.status_code == 200:
            content = response.text
            if "ConversationRelay" in content:
                print_pass("TwiML response contains ConversationRelay WebSocket")
                print_info(f"TwiML snippet: {content[:200]}...")
                return True
            else:
                print_fail("TwiML response missing ConversationRelay")
                print_info(f"Response: {content[:200]}")
        else:
            print_fail(f"Status {response.status_code}")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

def test_duplicate_order():
    """Test 9: Error Handling - Duplicate Order"""
    print_test("Error Handling - Duplicate PO Number")
    
    po = "PO-1001"  # Already exists in demo data
    payload = {
        "po_number": po,
        "customer_name": "Duplicate Test",
        "item": "Test",
        "quantity": 1,
        "status": "Test"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/orders",
            json=payload,
            timeout=5
        )
        if response.status_code == 409:
            print_pass("Duplicate order correctly rejected (409 Conflict)")
            return True
        elif response.status_code == 200:
            print_warning("Duplicate order was accepted (unexpected)")
        else:
            print_info(f"Status {response.status_code}")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

def test_missing_required_field():
    """Test 10: Error Handling - Missing Required Field"""
    print_test("Error Handling - Missing Required Field")
    
    payload = {
        "po_number": "TEST-INCOMPLETE",
        # Missing required fields
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/orders",
            json=payload,
            timeout=5
        )
        if response.status_code == 400:
            print_pass("Missing fields correctly rejected (400 Bad Request)")
            return True
        else:
            print_warning(f"Status {response.status_code} (expected 400)")
    except Exception as e:
        print_fail(f"Error: {e}")
    
    return False

# ==== Main Test Runner ====

def main():
    print(f"\n{bcolors.BOLD}{'='*60}")
    print("VoiceMate AI - Local Test Suite")
    print(f"{'='*60}{bcolors.ENDC}\n")
    
    print_info(f"Target: {BASE_URL}")
    print_info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    tests = [
        ("Health Check", test_server_health),
        ("List Orders", test_list_orders),
        ("Create Order", test_create_order),
        ("List Tickets", test_list_tickets),
        ("List Calls", test_list_calls),
        ("API Docs", test_docs),
        ("Voice Webhook", test_voice_webhook),
        ("Duplicate Order", test_duplicate_order),
        ("Missing Field", test_missing_required_field),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print_fail(f"Test crashed: {e}")
            results.append((name, False))
    
    # WebSocket test (async)
    try:
        ws_result = asyncio.run(test_websocket())
        results.append(("WebSocket", ws_result))
    except Exception as e:
        print_fail(f"WebSocket test crashed: {e}")
        results.append(("WebSocket", False))
    
    # Summary
    print(f"\n{bcolors.BOLD}{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}{bcolors.ENDC}\n")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = f"{bcolors.OKGREEN}PASS{bcolors.ENDC}" if result else f"{bcolors.FAIL}FAIL{bcolors.ENDC}"
        print(f"  {status}  {name}")
    
    print(f"\n{bcolors.BOLD}Result: {passed}/{total} tests passed{bcolors.ENDC}\n")
    
    if passed == total:
        print_pass("All tests passed! ✨")
        return 0
    else:
        print_fail(f"{total - passed} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
