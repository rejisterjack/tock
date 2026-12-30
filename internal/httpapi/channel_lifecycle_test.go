package httpapi

import (
	"encoding/json"
	"net/http"
	"testing"
)

func TestChannelPatchKeepsDisabledState(t *testing.T) {
	server, _, _ := newTestApp(t)
	const token = "change-me-api-token"
	base := server.URL + "/api/v1/channels"
	request := func(method, path, data string, want int) []byte {
		t.Helper()
		code, body := doJSON(t, method, path, token, []byte(data))
		if code != want {
			t.Fatalf("%s %s: got %d want %d (%s)", method, path, code, want, body)
		}
		return body
	}
	var ch channelJSON
	if err := json.Unmarshal(request(http.MethodPost, base, `{"kind":"email","name":"ops","config":{"to":["ops@example.com"]},"enabled":false}`, 201), &ch); err != nil || ch.ID == "" {
		t.Fatalf("create: %v", err)
	}
	path := base + "/" + ch.ID
	request(http.MethodPatch, path, `{"name":"night"}`, 200)
	request(http.MethodPatch, path, `{"unknown":true}`, 400)
	var result struct {
		Channels []channelJSON `json:"channels"`
	}
	if err := json.Unmarshal(request(http.MethodGet, base, "", 200), &result); err != nil || len(result.Channels) != 1 {
		t.Fatalf("list: %+v %v", result, err)
	}
	updated := result.Channels[0]
	if updated.ID != ch.ID || updated.Name != "night" || updated.Enabled || updated.Kind != ch.Kind || !updated.CreatedAt.Equal(ch.CreatedAt) {
		t.Fatalf("patch lost fields: %+v", updated)
	}
	request(http.MethodPatch, path, `{"enabled":true}`, 200)
	request(http.MethodDelete, path, "", 204)
	request(http.MethodPatch, path, `{"name":"gone"}`, 404)
	request(http.MethodDelete, path, "", 404)
}
