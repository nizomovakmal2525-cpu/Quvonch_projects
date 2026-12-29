package main

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
)

func run() error {
	const root = "D:\\QuvonchRender"
	if _, err := os.Stat("D:\\"); err != nil {
		return fmt.Errorf("D disk topilmadi")
	}
	if err := os.MkdirAll(root, 0700); err != nil {
		return err
	}
	file, err := syscall.UTF16PtrFromString(filepath.Join(root, "Saturn.lock"))
	if err != nil {
		return err
	}
	lock, err := syscall.CreateFile(file, syscall.GENERIC_WRITE, 0, nil, syscall.OPEN_ALWAYS, syscall.FILE_ATTRIBUTE_NORMAL, 0)
	if err != nil {
		return fmt.Errorf("Saturn oynasi allaqachon ochiq yoki D diskka yozib bo'lmaydi: %w", err)
	}
	defer syscall.CloseHandle(lock)
	fmt.Println("Quvonch Studio / Saturn / Ultra RTX")
	fmt.Println("D diskda paket tekshirilmoqda. Tayyor kadrlar saqlanadi.")
	dir, err := unpack(filepath.Join(root, "Temp"))
	if err != nil {
		return err
	}
	defer os.RemoveAll(dir)
	cmd := exec.Command(filepath.Join(os.Getenv("SystemRoot"), "System32", "cmd.exe"), "/d", "/c", "Start.cmd")
	cmd.Dir = dir
	cmd.Stdin, cmd.Stdout, cmd.Stderr = os.Stdin, os.Stdout, os.Stderr
	return cmd.Run()
}
func main() {
	if err := run(); err != nil {
		fmt.Println("Xato:", err)
		fmt.Println("Yopish uchun Enter bosing.")
		fmt.Scanln()
		os.Exit(1)
	}
}
