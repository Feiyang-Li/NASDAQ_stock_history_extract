from mitmproxy import http


identifier = "js_IFAZqXz"
localReplacer = "./web/js_IFAZqXz-6722a524.js"
# prerun process
def response(flow: http.HTTPFlow):
    if identifier in flow.request.path:
        try:
            with open(localReplacer, 'rb') as f:
                js_code = f.read()
            flow.response = http.Response.make(
                200,
                js_code,
                {"Content-Type": "application/javascript"}
            )
            print(f"[+] Replaced JS file for {flow.request.pretty_url}")
        except Exception as e:
            print(f"[!] Error loading local JS file: {e}")