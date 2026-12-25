"""外へ何も送らずに run.py を試すための、偽のAPI。python3 fake_server.py PORT MODE LOG
MODE：good（正しいJSON）、fence、bad_json、refusal、cut（max_tokens）、limit（429）、auth（401）、other_model、flaky（5回目だけ429、9回目だけ拒否）"""
import http.server, json, sys

PORT, MODE, LOG = int(sys.argv[1]), sys.argv[2], sys.argv[3]
COUNT = [0]
ANSWER = json.dumps({"contract_changes": [], "reread_for_behavior": ["f"], "reread_for_memory": [], "errors": [{"function": "get_window", "kind": "out_of_bounds_read", "when": "x"}], "decision": "stop"})


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        self.send_response(404), self.end_headers()

    do_HEAD = do_GET

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("content-length", 0)))
        with open(LOG, "a") as f:
            f.write(json.dumps({"path": self.path, "beta": self.headers.get("anthropic-beta"), "body": json.loads(body or b"{}")}, ensure_ascii=False) + "\n")
        COUNT[0] += 1
        mode = MODE if MODE != "flaky" else {5: "limit", 9: "refusal"}.get(COUNT[0], "good")
        if mode in ("limit", "auth"):
            code, kind = (429, "rate_limit_error") if mode == "limit" else (401, "authentication_error")
            data = json.dumps({"type": "error", "error": {"type": kind, "message": "test"}}).encode()
            self.send_response(code), self.send_header("content-type", "application/json"), self.send_header("x-should-retry", "false"), self.end_headers(), self.wfile.write(data)
            return
        text = {"good": ANSWER, "fence": f"```json\n{ANSWER}\n```", "bad_json": "誤りはありません。", "refusal": "", "cut": ANSWER[:40], "other_model": ANSWER}[mode]
        stop = {"refusal": "refusal", "cut": "max_tokens"}.get(mode, "end_turn")
        model = "claude-opus-4-8" if mode == "other_model" else "claude-opus-5-6"
        ev = [("message_start", {"message": {"id": "msg_1", "type": "message", "role": "assistant", "model": model, "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 1}}})]
        if text:
            ev += [("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}), ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": text}}), ("content_block_stop", {"index": 0})]
        ev += [("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 20}}), ("message_stop", {})]
        self.send_response(200), self.send_header("content-type", "text/event-stream"), self.end_headers()
        for k, v in ev:
            self.wfile.write(f"event: {k}\ndata: {json.dumps({'type': k} | v)}\n\n".encode())


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
