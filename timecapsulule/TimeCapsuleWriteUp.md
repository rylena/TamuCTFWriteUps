# Time Capsule Write-Up

## Challenge

> My friend Bob found an old drive of his with a bunch of images from his childhood dated back to 2007. You could almost call it a time capsule of sorts. To motivate people to go through the images, he has hidden a flag somewhere. Do you think you could try to find it for me?
>
> Flag format: `gigem{}`

Provided file:

- `time-capsule.tar.gz`

## TL;DR

The flag is not hidden in the image pixels. It is encoded in the file modification times of `memory_1` through `memory_17`.

If you take each file's `MM:SS` value, convert it into total seconds, and then interpret that integer as an ASCII code, the result spells the flag:

`gigem{byg0n3_3r4}`

## Initial Recon

The archive only contains a single file:

- `time-capsule.img`

`file` identifies it as an ext4 filesystem image. Since mounting was unnecessary, the quickest path was to inspect it with `7z`, which can list and extract ext filesystems directly.

Directory contents:

- `home/bob/nostalgia/memory_1.jpg`
- `home/bob/nostalgia/memory_2.jpg`
- `home/bob/nostalgia/memory_3.jpg`
- `home/bob/nostalgia/memory_4.jpg`
- `home/bob/nostalgia/memory_5.png`
- `home/bob/nostalgia/memory_6.jpg`
- `home/bob/nostalgia/memory_7.jpg`
- `home/bob/nostalgia/memory_8.jpg`
- `home/bob/nostalgia/memory_9.webp`
- `home/bob/nostalgia/memory_10.jpg`
- `home/bob/nostalgia/memory_11.jpg`
- `home/bob/nostalgia/memory_12.webp`
- `home/bob/nostalgia/memory_13.jpg`
- `home/bob/nostalgia/memory_14.jpg`
- `home/bob/nostalgia/memory_15.jpg`
- `home/bob/nostalgia/memory_16.avif`
- `home/bob/nostalgia/memory_17.jpg`

At first glance, this looks like a standard forensic/stego challenge, so the natural checks are:

- EXIF and metadata
- appended data
- LSB extraction
- deleted files and journal artifacts
- suspicious modern formats in a supposedly 2007 collection

Those checks are worth doing, but they are a distraction here. The actual signal is in the timestamps.

## The Key Observation

All of the files have modification times on `2007-01-01`, clustered tightly around `11:00` through `11:02`.

That is unusual enough to treat the times themselves as data.

For each `memory_N` file:

1. Read the modification time.
2. Convert `MM:SS` to total seconds from the top of the hour.
3. Interpret that integer as an ASCII character.

Example:

- `memory_1.jpg` -> `11:01:43` -> `1 * 60 + 43 = 103` -> ASCII `g`
- `memory_2.jpg` -> `11:01:45` -> `105` -> ASCII `i`
- `memory_3.jpg` -> `11:01:43` -> `103` -> ASCII `g`
- `memory_4.jpg` -> `11:01:41` -> `101` -> ASCII `e`
- `memory_5.png` -> `11:01:49` -> `109` -> ASCII `m`
- `memory_6.jpg` -> `11:02:03` -> `123` -> ASCII `{`

Continuing this through `memory_17` yields:

`gigem{byg0n3_3r4}`

## Full Decoding Table

| File | MTime | Seconds | ASCII |
|---|---:|---:|---:|
| `memory_1.jpg` | `11:01:43` | 103 | `g` |
| `memory_2.jpg` | `11:01:45` | 105 | `i` |
| `memory_3.jpg` | `11:01:43` | 103 | `g` |
| `memory_4.jpg` | `11:01:41` | 101 | `e` |
| `memory_5.png` | `11:01:49` | 109 | `m` |
| `memory_6.jpg` | `11:02:03` | 123 | `{` |
| `memory_7.jpg` | `11:01:38` | 98 | `b` |
| `memory_8.jpg` | `11:02:01` | 121 | `y` |
| `memory_9.webp` | `11:01:43` | 103 | `g` |
| `memory_10.jpg` | `11:00:48` | 48 | `0` |
| `memory_11.jpg` | `11:01:50` | 110 | `n` |
| `memory_12.webp` | `11:00:51` | 51 | `3` |
| `memory_13.jpg` | `11:01:35` | 95 | `_` |
| `memory_14.jpg` | `11:00:51` | 51 | `3` |
| `memory_15.jpg` | `11:01:54` | 114 | `r` |
| `memory_16.avif` | `11:00:52` | 52 | `4` |
| `memory_17.jpg` | `11:02:05` | 125 | `}` |

## Why This Works

The challenge theme is "time capsule", and the intended hiding place is literally the timestamps. The image contents are there to make analysts burn time on stego and filesystem recovery, but the important data is in the metadata attached to the files.

This is also why the flag decodes cleanly from the ordered file list:

- filenames provide the character order
- mtimes provide the character values

## PoC

A reproducible solver is included as:

- [solve_time_capsule.py](/home/rylen/Documents/CTFs/Tamu/time-capsule/solve_time_capsule.py)

It supports three input types:

- the original `time-capsule.tar.gz`
- the extracted `time-capsule.img`
- a directory containing the recovered `memory_*` files

### Usage

From the challenge directory:

```bash
python3 solve_time_capsule.py /home/rylen/Downloads/time-capsule.tar.gz
```

Or against the extracted image:

```bash
python3 solve_time_capsule.py ./time-capsule.img
```

Or against the extracted folder:

```bash
python3 solve_time_capsule.py ./extracted/home/bob/nostalgia
```

### Example Output

```text
[+] Found 17 memory files
memory_1.jpg     11:01:43  103  g
memory_2.jpg     11:01:45  105  i
memory_3.jpg     11:01:43  103  g
...
memory_17.jpg    11:02:05  125  }

[+] Flag: gigem{byg0n3_3r4}
```

## Final Flag

`gigem{byg0n3_3r4}`
