package lib

import (
	"testing"

	"github.com/TecharoHQ/anubis/lib/config"
)

func TestDSpacePolicyLoadsMetaDeny(t *testing.T) {
	pol, err := LoadPoliciesOrDefault(t.Context(), "../policies/dspace.yaml", 4, "info")
	if err != nil {
		t.Fatalf("load policies/dspace.yaml: %v", err)
	}
	found := false
	for _, b := range pol.Bots {
		if b.Name == "deny-meta-facebook-crawl" {
			found = true
			if b.Action != config.RuleDeny {
				t.Fatalf("expected DENY, got %q", b.Action)
			}
		}
	}
	if !found {
		t.Fatal("expected deny-meta-facebook-crawl in parsed bots")
	}
}
