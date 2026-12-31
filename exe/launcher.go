// Command ElfBuddy turns the whole pack into one double-clickable .exe.
//
// It is a self-extracting launcher: the Python runtime (with Tk) and the ElfBuddy
// pack are embedded in this binary. On the first run it unpacks them next to the
// exe, then starts  <home>/runtime/pythonw.exe  <home>/ElfBuddy.py  with the same
// arguments, so the program itself is unchanged and the user still has poses/,
// settings.txt and elfbuddy.log in plain sight.
//
// Rules that matter:
//   - runtime/** is ours: it is overwritten when the bundle version changes.
//   - the app files are the user's: they are created only when missing, never
//     overwritten, so their poses and settings survive an exe update.
//   - if the folder next to the exe is read-only (Program Files, a USB stick
//     without write access) it falls back to %LOCALAPPDATA%\ElfBuddy.
//   - whatever the child prints goes to elfbuddy.log if it exits badly, so a
//     crash is not silent on a machine that has no console attached.
package main

import (
	"archive/tar"
	"bytes"
	"compress/gzip"
	_ "embed"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"
)

//go:embed payload/payload.tar.gz
var payload []byte

// bundleVersion is stamped by build_exe.sh (-ldflags -X main.bundleVersion=...).
// A different version makes the launcher re-unpack runtime/ and check the app files.
var bundleVersion = "dev"

var markerName = ".elfbuddy_bundle"

// arguments that want a console, so the text the user asked for is visible
var consoleArgs = map[string]bool{
	"--check-update": true,
	"--check-github": true,
	"--open-github":  true,
	"--selftest":     true,
	"--version":      true,
	"--sheet":        true,
	"--help":         true,
	"-h":             true,
	"--quit":         true,
}

func stamp(msg string) string {
	return fmt.Sprintf("%s  LAUNCHER: %s", time.Now().Format("2006-01-02 15:04:05"), msg)
}

// logLine appends to elfbuddy.log, the same file the program writes its own log to.
// Failing to log must never stop the program from starting.
func logLine(dir, msg string) {
	line := stamp(msg)
	fmt.Fprintln(os.Stderr, line)
	fh, err := os.OpenFile(filepath.Join(dir, "elfbuddy.log"),
		os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		return
	}
	defer fh.Close()
	fmt.Fprintln(fh, line)
}

func readMarker(dir string) string {
	b, err := os.ReadFile(filepath.Join(dir, markerName))
	if err != nil {
		return ""
	}
	return strings.TrimSpace(string(b))
}

// home picks where the pack lives: beside the exe when we may write there.
func home(exeDir string) (string, bool) {
	probe := filepath.Join(exeDir, ".elfbuddy_write_test")
	if err := os.WriteFile(probe, []byte("x"), 0644); err == nil {
		os.Remove(probe)
		return exeDir, true
	}
	if env := os.Getenv("LOCALAPPDATA"); env != "" {
		dir := filepath.Join(env, "ElfBuddy")
		if err := os.MkdirAll(dir, 0755); err == nil {
			if err := os.WriteFile(filepath.Join(dir, markerName), []byte("x"), 0644); err == nil {
				os.Remove(filepath.Join(dir, markerName))
				return dir, false
			}
		}
	}
	return exeDir, true
}

// unpack writes the embedded tarball into dir. own ("runtime/") is allowed to
// replace files; the app files are only created when they do not exist yet.
func unpack(dir string) error {
	zr, err := gzip.NewReader(bytes.NewReader(payload))
	if err != nil {
		return fmt.Errorf("the embedded bundle is damaged: %w", err)
	}
	defer zr.Close()
	tr := tar.NewReader(zr)
	written, skipped := 0, 0
	for {
		hdr, err := tr.Next()
		if err == io.EOF {
			break
		}
		if err != nil {
			return err
		}
		if hdr.Typeflag != tar.TypeReg {
			continue
		}
		name := filepath.FromSlash(hdr.Name)
		if !strings.HasPrefix(name, "runtime"+string(os.PathSeparator)) {
			name = strings.TrimPrefix(name, "app"+string(os.PathSeparator))
		}
		if name == "" || strings.HasPrefix(name, "..") || filepath.IsAbs(name) {
			continue // never write outside the folder
		}
		target := filepath.Join(dir, name)
		if filepath.Dir(target) != dir && !strings.HasPrefix(target, dir+string(os.PathSeparator)) {
			continue
		}
		ours := strings.HasPrefix(filepath.ToSlash(hdr.Name), "runtime/")
		if !ours {
			if _, err := os.Stat(target); err == nil {
				skipped++ // the user's file: leave it alone
				continue
			}
		}
		if err := os.MkdirAll(filepath.Dir(target), 0755); err != nil {
			return err
		}
		mode := os.FileMode(hdr.Mode & 0777)
		if mode == 0 {
			mode = 0644
		}
		out, err := os.OpenFile(target, os.O_CREATE|os.O_TRUNC|os.O_WRONLY, mode)
		if err != nil {
			return err
		}
		if _, err := io.Copy(out, tr); err != nil {
			out.Close()
			return err
		}
		out.Close()
		written++
	}
	if written == 0 && skipped == 0 {
		return fmt.Errorf("the embedded bundle held no files")
	}
	return nil
}

func pickInterpreter(runtimeDir string, wantConsole bool) string {
	names := []string{"pythonw.exe", "python.exe"}
	if wantConsole {
		names = []string{"python.exe", "pythonw.exe"}
	}
	for _, n := range names {
		if p := filepath.Join(runtimeDir, n); exists(p) {
			return p
		}
	}
	// a bundle built on this machine (used by the linux test harness)
	for _, n := range []string{"pythonw.exe", "python.exe", "python3", "python"} {
		if p := filepath.Join(runtimeDir, n); exists(p) {
			return p
		}
	}
	return ""
}

func exists(p string) bool {
	_, err := os.Stat(p)
	return err == nil
}

func main() {
	exe, err := os.Executable()
	if err != nil {
		exe = "ElfBuddy.exe"
	}
	exeDir := filepath.Dir(exe)

	dir, besideExe := home(exeDir)
	app := filepath.Join(dir, "ElfBuddy.py")
	rt := filepath.Join(dir, "runtime")

	if readMarker(dir) != bundleVersion || !exists(app) || !exists(rt) {
		logLine(dir, fmt.Sprintf("unpacking ElfBuddy %s into %s (first run or new version)",
			bundleVersion, dir))
		if err := unpack(dir); err != nil {
			logLine(dir, fmt.Sprintf("ERROR: could not unpack (%s)", err))
			notify("ElfBuddy", "ElfBuddy could not prepare its files:\n\n"+err.Error())
			os.Exit(1)
		}
		os.WriteFile(filepath.Join(dir, markerName), []byte(bundleVersion), 0644)
		logLine(dir, "unpacked: runtime/ + the pack files (your own files were not replaced)")
	}
	if !besideExe {
		logLine(dir, "note: the folder of the exe is read-only, using this folder instead")
	}

	interp := pickInterpreter(rt, wantConsole(os.Args[1:]))
	if interp == "" {
		msg := "the bundled Python runtime is missing (runtime/pythonw.exe)"
		logLine(dir, "ERROR: "+msg)
		notify("ElfBuddy", msg)
		os.Exit(1)
	}

	cmd := exec.Command(interp, append([]string{app}, os.Args[1:]...)...)
	cmd.Dir = dir
	// a relocated tree still has to find Tcl/Tk
	for _, kv := range [][2]string{
		{"TCL_LIBRARY", filepath.Join(rt, "tcl", "tcl8.6")},
		{"TK_LIBRARY", filepath.Join(rt, "tcl", "tk8.6")},
		{"PATH", rt + string(os.PathListSeparator) + os.Getenv("PATH")},
	} {
		if exists(kv[1]) || kv[0] == "PATH" {
			cmd.Env = append(os.Environ(), kv[0]+"="+kv[1])
		}
	}
	var buf bytes.Buffer
	// A text command (--check-update, --version, --selftest, --quit) has to show
	// its answer, so it goes to the terminal as well as into the buffer we keep
	// for the log. Plain double-click has no terminal, so only the buffer.
	if wantConsole(os.Args[1:]) {
		cmd.Stdout = io.MultiWriter(&buf, os.Stdout)
		cmd.Stderr = io.MultiWriter(&buf, os.Stderr)
	} else {
		cmd.Stdout = &buf
		cmd.Stderr = &buf
	}
	cmd.Stdin = os.Stdin

	err = cmd.Run()
	out := strings.TrimRight(buf.String(), "\n")
	if out != "" && !wantConsole(os.Args[1:]) {
		// nothing else can see this text, so keep it in the log
		for _, line := range strings.Split(out, "\n") {
			if strings.TrimSpace(line) != "" {
				logLine(dir, "RUNTIME: "+line)
			}
		}
	}
	if err != nil {
		logLine(dir, fmt.Sprintf("the program stopped with an error (%s)", err))
		os.Exit(1)
	}
}

func wantConsole(args []string) bool {
	for _, a := range args {
		if consoleArgs[a] {
			return true
		}
	}
	return false
}
