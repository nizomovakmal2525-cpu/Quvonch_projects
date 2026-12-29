// Build only with the owner's private package. No network, elevation or startup registration.
package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	_ "embed"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
)

//go:embed saturn.zip
var payload []byte
var digest string

func unpack(root string) (string, error) {
	if fmt.Sprintf("%x", sha256.Sum256(payload)) != digest {
		return "", fmt.Errorf("Paket buzilgan. Qayta yuklang.")
	}
	z, err := zip.NewReader(bytes.NewReader(payload), int64(len(payload)))
	if err != nil {
		return "", err
	}
	if err = os.MkdirAll(root, 0700); err != nil {
		return "", err
	}
	dir, err := os.MkdirTemp(root, "Saturn-")
	if err != nil {
		return "", err
	}
	ok := false
	defer func() {
		if !ok {
			os.RemoveAll(dir)
		}
	}()
	remaining := uint64(32 << 20)
	for _, f := range z.File {
		if !filepath.IsLocal(f.Name) || strings.ContainsAny(f.Name, "/\\:") || !f.Mode().IsRegular() || f.UncompressedSize64 > remaining {
			return "", fmt.Errorf("Paket tarkibi noto'g'ri")
		}
		remaining -= f.UncompressedSize64
		r, e := f.Open()
		if e != nil {
			return "", e
		}
		data, e := io.ReadAll(io.LimitReader(r, int64(f.UncompressedSize64)+1))
		r.Close()
		if e != nil || uint64(len(data)) != f.UncompressedSize64 {
			return "", fmt.Errorf("Fayl buzilgan: %s", f.Name)
		}
		out, e := os.OpenFile(filepath.Join(dir, f.Name), os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if e != nil {
			return "", e
		}
		_, e = out.Write(data)
		closed := out.Close()
		if e != nil {
			return "", e
		}
		if closed != nil {
			return "", closed
		}
	}
	if _, err = os.Stat(filepath.Join(dir, "Start.cmd")); err != nil {
		return "", err
	}
	ok = true
	return dir, nil
}
