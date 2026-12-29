package main

import (
	"crypto/sha256"
	"fmt"
	"os"
	"path/filepath"
	"testing"
)

func TestUnpack(t *testing.T) {
	d := t.TempDir()
	digest = "broken"
	if _, err := unpack(d); err == nil {
		t.Fatal("bad hash accepted")
	}
	digest = fmt.Sprintf("%x", sha256.Sum256(payload))
	dir, err := unpack(d)
	if err != nil {
		t.Fatal(err)
	}
	for _, f := range []string{"Start.cmd", "voice.wav", "saturn.py", "saturn_scene.py", "times", "words.ass"} {
		if _, err := os.Stat(filepath.Join(dir, f)); err != nil {
			t.Fatal(err)
		}
	}
}
