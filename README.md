# loveme

loveme is a fast automated file manager for Android.
Move, restore, search and clean files by extension with size, duplicate handling and undo.

Made by ZB.
Owner: Zain Ul Abidin

## Install
pip install loveme

## API

- `loveme.sf(folder)` - All files in this folder only
- `loveme.sf(folder, ".jpg")` - Only .jpg in this folder only
- `loveme.sf(folder, "all")` - All extensions in this folder only
- `loveme.sf(folder, "all", "all")` - All extensions in folder + all subfolders
- `loveme.sf(folder, "all", ".jpg")` - Only .jpg in folder + all subfolders
- `loveme.sf(folder, "Videos", "all")` - All files in folder + Videos folder
- `loveme.sf(folder, "Videos", ".jpg")` - Only .jpg in folder + Videos folder

Same structure works for `rf`, `df`, `ft`.
- `loveme.er(".jpg")` - Move .jpg from everywhere to trash
- `loveme.er("all", "all")` - Move everything from everywhere to trash
- `loveme.rt()` - Delete trash permanently
- `loveme.cbrf()` - Restore files from folder remove
- `loveme.cber()` - Restore files from everywhere remove

## New in 0.5.0

- `loveme.tf(source, destination)` - Move all data from source to destination. If 2 or more folders match source, show all full paths and ask user to choose. If destination does not exist, create new folder at that path.
- `loveme.saf(".jpg", ".mp4")` - Show files with given extensions from whole phone with name, full path and size
- `loveme.saf()` - Show all user files from whole phone with name, full path and size. System files are excluded for performance on low-end devices.
- `loveme.ssf()` - Show only phone system files with name, full path and size
- `loveme.undo()` - Undo last move done by `tf()`
## New in 0.5.3
Just fix bugs 
## Rules
- `rf` and `er` only move to trash, never delete directly.
- Only `er` and `rt` ask for confirmation (y/n).
- Trash is at ~/loveme_trash
