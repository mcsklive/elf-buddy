//go:build !windows

package main

// Off Windows there is no message box to show; stderr is enough for the tests.
func notify(title, text string) {
	print(title + ": " + text + "\n")
}
