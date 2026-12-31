//go:build windows

package main

import (
	"syscall"
	"unsafe"
)

// notify shows a normal Windows dialog. A double-click that silently fails is the
// worst possible outcome for a desktop pet, so a real message box is worth the
// handful of lines. user32!MessageBoxW, no cgo needed.
func notify(title, text string) {
	user32 := syscall.NewLazyDLL("user32.dll")
	messageBoxW := user32.NewProc("MessageBoxW")
	w, _ := syscall.UTF16PtrFromString(text)
	t, _ := syscall.UTF16PtrFromString(title)
	messageBoxW.Call(0, uintptr(unsafe.Pointer(w)), uintptr(unsafe.Pointer(t)), 0x00000010)
}
