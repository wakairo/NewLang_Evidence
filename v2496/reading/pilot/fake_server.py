"""外へ何も送らずに run.py を試すための、偽のAPI。python3 fake_server.py PORT MODE LOG
MODE：good、fence、bad_json、refusal、cut、other_model、auth（401）、credit（400、残高不足）、
flaky（1つ目のまとまりで、1回が拒否、2回がerrored、1回がexpired）、lost（まとまりを受け取った後、返事をせずに切る）、big（入力が長すぎる）、slow（終わるまで長い）"""
import collections, http.server, json, sys, threading, time

PORT, MODE, LOG = int(sys.argv[1]), sys.argv[2], sys.argv[3]
BATCHES, POLLS, COUNT, LOCK = {}, collections.Counter(), [0], threading.Lock()
ANSWER = json.dumps({"contract_changes": [], "reread_for_behavior": ["f"], "reread_for_memory": [], "errors": [{"function": "get_window", "kind": "out_of_bounds_read", "when": "x"}], "decision": "stop"})


def message(mode):
    text = {"fence": f"```json\n{ANSWER}\n```", "bad_json": "誤りはありません。", "refusal": "", "cut": ANSWER[:40]}.get(mode, ANSWER)
    return {"id": "msg_1", "type": "message", "role": "assistant", "model": "claude-opus-4-8" if mode == "other_model" else "claude-opus-5-6",
            "content": [{"type": "thinking", "thinking": "", "signature": "x"}] + ([{"type": "text", "text": text}] if text else []),
            "stop_reason": {"refusal": "refusal", "cut": "max_tokens"}.get(mode, "end_turn"), "stop_sequence": None, "usage": {"input_tokens": 5000, "output_tokens": 4000}}


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, data, code=200):
        data = data.encode() if isinstance(data, str) else json.dumps(data).encode()
        self.send_response(code), self.send_header("content-length", str(len(data))), self.end_headers(), self.wfile.write(data)

    def error(self, code, kind, text):
        self.send({"type": "error", "error": {"type": kind, "message": text}}, code)

    def batch(self, i):
        POLLS[i] += 1
        n, done = len(BATCHES[i][0]), POLLS[i] > (15 if MODE == "slow" else 2)
        return {"id": i, "created_at": BATCHES[i][1], "processing_status": "ended" if done else "in_progress", "request_counts": {"processing": 0 if done else n, "succeeded": n if done else 0, "errored": 0, "canceled": 0, "expired": 0}}

    def do_GET(self):
        p = self.path.split("?")[0].split("/")
        if len(p) == 4:
            return self.send({"data": [self.batch(i) for i in BATCHES], "has_more": False})
        if len(p) == 5:
            return self.send(self.batch(p[4]))
        rows = []
        for at, r in enumerate(BATCHES[p[4]][0]):
            res = {"type": "succeeded", "message": message("refusal" if MODE == "flaky" and at == 9 else MODE)}
            if MODE == "flaky" and p[4] == "msgbatch_1" and at in (3, 4, 5):
                res = {"type": "expired"} if at == 5 else {"type": "errored", "error": {"type": "error", "error": {"type": "api_error", "message": "test"}}}
            rows.append(json.dumps({"custom_id": r["custom_id"], "result": res}))
        self.send("\n".join(reversed(rows)) + "\n")

    def openai(self, body):
        """OpenAI の Responses API のふり。oflaky は5回目が429（やり直せば通る）、9回目が拒否、12回目が切れ"""
        with LOCK:
            COUNT[0] += 1
            at = COUNT[0]
        bad = {"ocredit": (429, "insufficient_quota", "credit_balance_exhausted"), "ocyber": (400, "invalid_request_error", "cyber_policy"), "oauth": (401, "invalid_request_error", "invalid_api_key")}.get(MODE) or (MODE == "oflaky" and at == 5 and (429, "rate_limit_error", "rate_limit_exceeded"))
        if MODE == "olater" and at > 20:
            bad = (429, "insufficient_quota", "credit_balance_exhausted")
        if bad:
            return self.send({"error": {"type": bad[1], "code": bad[2], "message": "test " + self.headers["authorization"]}}, bad[0])
        kind = {9: "refusal", 12: "cut"}.get(at) if MODE == "oflaky" else None
        if MODE == "otop":  # top/ の形。いつも「主張は正しい」、いつも utf8asn1str を指す
            ask = '{"claim_is_true": true, "why": "x"}' if "claim_is_true" in body["input"] else '{"errors": [{"function": "f", "kind": "other", "when": "x"}, {"function": "utf8asn1str()", "kind": "invalid_free", "when": "x"}]}'
        else:
            ask = ANSWER
        part = {"type": "refusal", "refusal": "no"} if kind == "refusal" else {"type": "output_text", "text": ask, "annotations": []}
        self.send({"id": "resp_1", "object": "response", "model": "gpt-6.3-astra" if MODE == "oother" else body["model"], "status": "incomplete" if kind == "cut" else "completed", "error": None,
                   "incomplete_details": {"reason": "max_output_tokens"} if kind == "cut" else None,
                   "output": [{"type": "reasoning", "id": "rs_1", "summary": []}] + ([] if kind == "cut" else [{"type": "message", "id": "msg_1", "role": "assistant", "status": "completed", "content": [part]}]),
                   "usage": {"input_tokens": 5000, "input_tokens_details": {"cached_tokens": 0}, "output_tokens": 4000, "output_tokens_details": {"reasoning_tokens": 3500}, "total_tokens": 9000}})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        with LOCK, open(LOG, "a") as f:
            f.write(json.dumps({"path": self.path, "headers": sorted(k.lower() for k in self.headers), "body": body}, ensure_ascii=False) + "\n")
        if self.path == "/v1/responses":
            return self.openai(body)
        if MODE == "auth":
            return self.error(401, "authentication_error", "invalid x-api-key " + self.headers["x-api-key"])
        if MODE == "credit":
            return self.error(400, "invalid_request_error", "Your credit balance is too low to access the Anthropic API.")
        if self.path.endswith("count_tokens"):
            return self.send({"input_tokens": 500000 if MODE == "big" else 5000})
        if self.path.endswith("batches"):
            i = f"msgbatch_{len(BATCHES) + 1}"
            BATCHES[i] = body["requests"], time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            if MODE == "lost" and len(BATCHES) == 1:
                return self.connection.close()
            return self.send(self.batch(i))
        self.send(message(MODE))


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
