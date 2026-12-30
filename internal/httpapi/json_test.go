package httpapi

import (
	"net/http/httptest"
	"strings"
	"testing"
)

func TestReadOneCompleteObject(t *testing.T) {
	const valid = `{"name":"東京"}`
	for _, c := range []struct {
		name, body string
		ok         bool
	}{
		{"unicode", valid + "\n", true},
		{"invalid encoding", "{\"name\":\"\xff\"}", false},
		{"two objects", valid + " {}", false},
		{"extra bytes", valid + "x", false},
		{"null", "null", false},
		{"oversize whitespace", valid + strings.Repeat(" ", 1<<20), false},
	} {
		t.Run(c.name, func(t *testing.T) {
			req := httptest.NewRequest("POST", "/api/v1/checks", strings.NewReader(c.body))
			rec := httptest.NewRecorder()
			var target struct {
				Name string `json:"name"`
			}
			accepted := new(Server).readJSON(rec, req, &target)
			if accepted != c.ok || (!accepted && rec.Code != 400) || (accepted && target.Name != "東京") {
				t.Fatalf("accepted=%t status=%d", accepted, rec.Code)
			}
		})
	}
}
