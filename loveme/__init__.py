from pathlib import Path
import shutil
import json
import os

__version__ = "0.5.2"

TRASH_FOLDER = Path.home() / "loveme_trash"
TRASH_MAP_FILE = TRASH_FOLDER / "restore_map.json"
HISTORY_FILE = Path.home() / "loveme_history.json"

USER_SKIP_DIRS = {"Android", "lost+found", "cache", "LOST.DIR"}
SYSTEM_ROOTS = [Path("/system"), Path("/vendor"), Path("/product"), Path("/odm"), Path("/apex")]


def _load_map():
    if TRASH_MAP_FILE.exists():
        return json.loads(TRASH_MAP_FILE.read_text())
    return {}


def _save_map(data):
    TRASH_FOLDER.mkdir(exist_ok=True)
    TRASH_MAP_FILE.write_text(json.dumps(data, indent=2))


def _move_to_trash(file_path):
    TRASH_FOLDER.mkdir(exist_ok=True)
    dest = TRASH_FOLDER / file_path.name
    counter = 1
    while dest.exists():
        dest = TRASH_FOLDER / f"{file_path.stem}_{counter}{file_path.suffix}"
        counter += 1
    shutil.move(str(file_path), str(dest))
    data = _load_map()
    data[dest.name] = str(file_path)
    _save_map(data)


def _is_extension(value):
    return value.startswith(".")


def _match(file, extensions):
    # extensions is None = all extensions
    if extensions is None:
        return True
    return file.name.endswith(tuple(extensions))


def _resolve_files(folder, args):
    # Returns list of files based on your structure
    path = Path(folder)
    if not path.exists():
        print(f"Folder not found: {folder}")
        return []
    args = list(args)

    # Case 0: sf(folder) -> only this folder, all extensions
    if len(args) == 0:
        return [f for f in path.iterdir() if f.is_file()]

    # Case 1: sf(folder, ".jpg") OR sf(folder, "all") OR sf(folder, "Videos")
    if len(args) == 1:
        a = args[0]
        if a == "all":
            return [f for f in path.iterdir() if f.is_file()]
        if _is_extension(a):
            return [f for f in path.iterdir() if f.is_file() and f.name.endswith(a)]

        # Named subfolder, all extensions in main + named
        sub = path / a
        files = [f for f in path.iterdir() if f.is_file()]
        if sub.exists():
            files += [f for f in sub.iterdir() if f.is_file()]
        else:
            print(f"Folder not found: {a}")
        return files

    # Case 2: sf(folder, X, Y)
    if len(args) == 2:
        first, second = args

        # sf(folder, "all", "all") -> folder + all subfolders recursive, all extensions
        if first == "all" and second == "all":
            return [f for f in path.rglob("*") if f.is_file()]

        # sf(folder, "all", ".jpg") -> folder + all subfolders recursive, only .jpg
        if first == "all" and _is_extension(second):
            return [f for f in path.rglob("*") if f.is_file() and f.name.endswith(second)]

        # sf(folder, "Videos", "all") -> folder + Videos, all extensions
        if second == "all":
            sub = path / first
            files = [f for f in path.iterdir() if f.is_file()]
            if sub.exists():
                files += [f for f in sub.iterdir() if f.is_file()]
            else:
                print(f"Folder not found: {first}")
            return files

        # sf(folder, "Videos", ".jpg") -> folder + Videos, only .jpg
        if _is_extension(second):
            sub = path / first
            files = [f for f in path.iterdir() if f.is_file() and f.name.endswith(second)]
            if sub.exists():
                files += [f for f in sub.iterdir() if f.is_file() and f.name.endswith(second)]
            else:
                print(f"Folder not found: {first}")
            return files

    print(
        "Invalid arguments. Use: folder, folder + extension, folder + all, "
        "folder + all + all, folder + subfolder + all, "
        "folder + subfolder + extension"
    )
    return []


def sf(folder, *args):
    for file in _resolve_files(folder, args):
        print(file)


def rf(folder, *args):
    for file in _resolve_files(folder, args):
        _move_to_trash(file)
        print(f"Moved to trash: {file}")


def er(*args):
    confirm = input(
        "Are you sure? This will move files from everywhere to trash. (y/n): "
    ).lower()
    if confirm != "y":
        print("Cancelled.")
        return

    if len(args) == 0 or args == ("all",) or args == ("all", "all"):
        search = Path.home().rglob("*")
        for file in search:
            if file.is_file():
                try:
                    _move_to_trash(file)
                    print(f"Moved to trash: {file}")
                except Exception:
                    pass
        return

    if len(args) == 1 and _is_extension(args[0]):
        for file in Path.home().rglob("*"):
            if file.is_file() and file.name.endswith(args[0]):
                try:
                    _move_to_trash(file)
                    print(f"Moved to trash: {file}")
                except Exception:
                    pass
        return

    if len(args) == 2 and args[0] == "all" and _is_extension(args[1]):
        for file in Path.home().rglob("*"):
            if file.is_file() and file.name.endswith(args[1]):
                try:
                    _move_to_trash(file)
                    print(f"Moved to trash: {file}")
                except Exception:
                    pass
        return

    print("Invalid arguments for er.")


def rt():
    confirm = input(
        "Are you sure? This will delete trash permanently. (y/n): "
    ).lower()
    if confirm != "y":
        print("Cancelled.")
        return

    if TRASH_FOLDER.exists():
        shutil.rmtree(TRASH_FOLDER)
        print("Trash deleted.")
    else:
        print("Trash is empty.")


def df(folder, *args):
    path = Path(folder)
    if not path.exists():
        print(f"Folder not found: {folder}")
        return

    # df(folder) -> delete folder itself
    if len(args) == 0:
        shutil.rmtree(path)
        print(f"Folder deleted: {folder}")
        return

    # df(folder, "all", "all") -> delete folder completely with all subfolders
    if args == ("all", "all"):
        shutil.rmtree(path)
        print(f"Folder and all subfolders deleted: {folder}")
        return

    files = _resolve_files(folder, args)
    for file in files:
        file.unlink()
        print(f"Deleted: {file}")


def ft(folder, *args):
    source = Path(folder)
    if not source.exists():
        print(f"Folder not found: {folder}")
        return

    downloads = Path.home() / "Downloads"
    downloads.mkdir(exist_ok=True)

    while True:
        new_name = input("Enter new backup folder name: ")
        dest = downloads / new_name
        if dest.exists():
            print("Folder already exists. Please enter a new name.")
        else:
            break

    dest.mkdir()
    files = (
        _resolve_files(folder, args)
        if len(args) > 0
        else [f for f in source.iterdir() if f.is_file()]
    )

    for file in files:
        target = dest / file.name
        counter = 1
        while target.exists():
            target = dest / f"{file.stem}_{counter}{file.suffix}"
            counter += 1
        shutil.move(str(file), str(target))

    print(f"Files moved to: {dest}")


def cbrf():
    cber()


def cber():
    data = _load_map()
    if not data:
        print("Nothing to restore.")
        return

    for trash_name, original_path in list(data.items()):
        trash_file = TRASH_FOLDER / trash_name
        original = Path(original_path)
        if trash_file.exists():
            original.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(trash_file), str(original))
            print(f"Restored: {original}")
            del data[trash_name]

    _save_map(data)


# ---------------------------------------------------------------
# Version 0.5.0 additions
# ---------------------------------------------------------------

def _phone_root():
    sdcard = Path("/storage/emulated/0")
    return sdcard if sdcard.exists() else Path.home()


def _walk_files(root, skip_dirs=frozenset(), skip_hidden=True):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if d not in skip_dirs and not (skip_hidden and d.startswith("."))
        ]
        for name in filenames:
            if skip_hidden and name.startswith("."):
                continue
            yield Path(dirpath) / name


def _file_size(path):
    try:
        return path.stat().st_size
    except OSError:
        return 0


def _readable_size(size):
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(size)
    for unit in units:
        if value < 1024 or unit == units[-1]:
            break
        value /= 1024
    if unit == "B":
        return f"{int(value)} B"
    return f"{value:.2f} {unit}"


def _unique_path(target):
    candidate = target
    counter = 1
    while candidate.exists():
        candidate = target.with_name(f"{target.stem}_{counter}{target.suffix}")
        counter += 1
    return candidate


def _load_history():
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text())
    return []


def _save_history(data):
    HISTORY_FILE.write_text(json.dumps(data, indent=2))


def _choose_folder(source):
    given = Path(source)
    if given.is_absolute() and given.is_dir():
        return given

    key = given.as_posix().strip("/")
    matches = []

    for dirpath, dirnames, _ in os.walk(_phone_root()):
        dirnames[:] = [
            d for d in dirnames
            if d not in USER_SKIP_DIRS and not d.startswith(".")
        ]
        for d in dirnames:
            full = Path(dirpath) / d
            posix = full.as_posix()
            if posix == key or posix.endswith("/" + key):
                matches.append(full)

    if not matches:
        print(f"Folder not found: {source}")
        return None

    if len(matches) == 1:
        return matches[0]

    for index, match in enumerate(matches, 1):
        print(f"{index}. {match}")

    choice = input("Choose a number: ").strip()
    if not choice.isdigit() or not 1 <= int(choice) <= len(matches):
        print("Cancelled.")
        return None

    return matches[int(choice) - 1]


def tf(source, destination):
    src = _choose_folder(source)
    if src is None:
        return

    dest = Path(destination)
    if not dest.is_absolute():
        dest = Path.home() / dest

    src_resolved = src.resolve()
    dest_resolved = dest.resolve()

    if src_resolved == dest_resolved:
        print("Source and destination are the same.")
        return

    if src_resolved in dest_resolved.parents:
        print("Destination cannot be inside source.")
        return

    items = list(src.iterdir())
    if not items:
        print("Source folder is empty.")
        return

    dest_created = not dest.exists()
    dest.mkdir(parents=True, exist_ok=True)

    moves = []

    try:
        for item in items:
            target = _unique_path(dest / item.name)
            shutil.move(str(item), str(target))
            moves.append({
                "from": str(item),
                "to": str(target),
            })

        # Remove the now-empty source directory.
        src.rmdir()

    except Exception as error:
        # Restore moved items if the transfer or source-folder removal fails.
        for move in reversed(moves):
            current = Path(move["to"])
            original = Path(move["from"])
            if current.exists() and not original.exists():
                original.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(current), str(original))

        if dest_created and dest.exists() and not any(dest.iterdir()):
            dest.rmdir()

        print(f"Transfer failed: {error}")
        return

    history = _load_history()
    history.append({
        "source": str(src),
        "destination": str(dest),
        "dest_created": dest_created,
        "source_removed": True,
        "moves": moves,
    })
    _save_history(history)

    print(f"Moved {len(moves)} items to: {dest}")
    print(f"Source folder deleted: {src}")


def _print_extension_summary(counts):
    if not counts:
        print("\nNo files found.")
        return

    print("\n--- Extension Summary ---")
    for ext, count in sorted(counts.items()):
        print(f"{ext}: {count} files")

    print(f"Total files: {sum(counts.values())}")


def saf(*extensions):
    exts = tuple(e.lower() for e in extensions) or None
    counts = {}

    for file in _walk_files(_phone_root(), USER_SKIP_DIRS):
        if exts and not file.name.lower().endswith(exts):
            continue

        ext = file.suffix.lower() or "[no extension]"
        counts[ext] = counts.get(ext, 0) + 1

        print(
            f"{file.name} | {file} | "
            f"{_readable_size(_file_size(file))}"
        )

    _print_extension_summary(counts)


def ssf():
    counts = {}

    for root in SYSTEM_ROOTS:
        if not root.exists():
            continue

        for file in _walk_files(root, skip_hidden=False):
            ext = file.suffix.lower() or "[no extension]"
            counts[ext] = counts.get(ext, 0) + 1

            print(
                f"{file.name} | {file} | "
                f"{_readable_size(_file_size(file))}"
            )

    _print_extension_summary(counts)


def undo():
    history = _load_history()
    if not history:
        print("Nothing to undo.")
        return

    last = history[-1]
    restored = 0

    # Recreate the original source directory before restoring its contents.
    source = Path(last["source"])
    source.mkdir(parents=True, exist_ok=True)

    for move in reversed(last["moves"]):
        current = Path(move["to"])
        original = Path(move["from"])

        if not current.exists():
            continue

        original.parent.mkdir(parents=True, exist_ok=True)

        if original.exists():
            print(f"Skipped, already exists: {original}")
            continue

        shutil.move(str(current), str(original))
        restored += 1

    # Remove the history entry only after attempting the undo.
    history.pop()

    dest = Path(last["destination"])
    if last.get("dest_created", False) and dest.exists() and not any(dest.iterdir()):
        dest.rmdir()

    _save_history(history)
    print(f"Restored {restored} items to: {last['source']}")
