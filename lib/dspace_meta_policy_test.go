package lib

import (
	"testing"

	"github.com/TecharoHQ/anubis/lib/config"
)

func TestDSpacePolicyLoadsMetaDeny(t *testing.T) {
	pol, err := LoadPoliciesOrDefault(t.Context(), "../policies/dspace.yaml", 4, "info", false)
	if err != nil {
		t.Fatalf("load policies/dspace.yaml: %v", err)
	}
	foundMeta := false
	foundShib := false
	for _, b := range pol.Bots {
		if b.Name == "deny-meta-facebook-crawl" {
			foundMeta = true
			if b.Action != config.RuleDeny {
				t.Fatalf("expected DENY, got %q", b.Action)
			}
		}
		if b.Name == "dspace-shibboleth-sso" {
			foundShib = true
			if b.Action != config.RuleAllow {
				t.Fatalf("expected ALLOW, got %q", b.Action)
			}
		}
	}
	if !foundMeta {
		t.Fatal("expected deny-meta-facebook-crawl in parsed bots")
	}
	if !foundShib {
		t.Fatal("expected dspace-shibboleth-sso in parsed bots")
	}
}
