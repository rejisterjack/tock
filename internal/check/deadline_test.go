package check

import (
	"github.com/rejisterjack/tock/internal/model"
	"testing"
	"time"
)

func TestDeadlineAcrossOffsetChange(t *testing.T) {
	last := time.Date(2026, 3, 8, 1, 59, 0, 0, time.FixedZone("before", -5*3600))
	due := time.Date(2026, 3, 8, 3, 1, 0, 0, time.FixedZone("after", -4*3600))
	c := model.Check{LastPingAt: &last, Status: model.StatusUp, PeriodSeconds: 60, GraceSeconds: 60}
	if !DueAt(c).Equal(due) || IsOverdue(c, due) || !IsOverdue(c, due.Add(time.Nanosecond)) || DisplayStatus(c, due) != model.DisplayGrace {
		t.Fatal("wrong grace boundary")
	}
}
func TestRejectInvalidText(t *testing.T) {
	for _, name := range []string{"bad\u0085name", "bad\xffname"} {
		if ValidateName(name) == nil {
			t.Errorf("accepted %q", name)
		}
	}
}
func BenchmarkGraceStatus(b *testing.B) {
	c := model.Check{CreatedAt: time.Unix(1, 0), Status: model.StatusUp, PeriodSeconds: 60, GraceSeconds: 60}
	now := time.Unix(70, 0)
	for b.Loop() {
		if DisplayStatus(c, now) != model.DisplayGrace {
			b.Fatal("not in grace")
		}
	}
}
