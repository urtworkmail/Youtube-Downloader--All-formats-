from pytubefix import YouTube
import os, subprocess, sys

# 1. ask for URL
url = input("Paste YouTube URL: ").strip()

yt = YouTube(url)
print(f"\nTitle: {yt.title}")

# 2. ask for mode
print("""
Choose download type:
1. Audio Only
2. Video Only (no sound)
3. Best quality — download video + audio separately then merge into one file
4. Normal YT Video (progressive mp4, audio+video together, max 720p)
""")
choice = input("Enter 1-4: ").strip()

out_dir = "downloads"
os.makedirs(out_dir, exist_ok=True)

if choice == "1":
    # Audio Only
    stream = yt.streams.filter(only_audio=True).order_by("abr").desc().first()
    print(f"Downloading audio: {stream.abr} {stream.mime_type}")
    path = stream.download(output_path=out_dir)
    # optional rename to .mp3 (it's actually m4a/aac)
    base, _ = os.path.splitext(path)
    os.rename(path, base + ".m4a")
    print("Saved to:", base + ".m4a")

elif choice == "2":
    # Video Only
    stream = yt.streams.filter(only_video=True, file_extension="mp4").order_by("resolution").desc().first()
    print(f"Downloading video only: {stream.resolution}")
    path = stream.download(output_path=out_dir, filename_prefix="video_only_")
    print("Saved to:", path)

elif choice == "3":
    # Separate best streams, then merge
    video = yt.streams.filter(only_video=True, file_extension="mp4").order_by("resolution").desc().first()
    audio = yt.streams.filter(only_audio=True).order_by("abr").desc().first()
    print(f"Video: {video.resolution}, Audio: {audio.abr}")

    v_path = video.download(output_path=out_dir, filename="temp_video.mp4")
    a_path = audio.download(output_path=out_dir, filename="temp_audio.m4a")

    output = os.path.join(out_dir, f"{yt.video_id}_merged.mp4")

    # try ffmpeg merge
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", v_path, "-i", a_path, "-c:v", "copy", "-c:a", "aac", output],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        os.remove(v_path)
        os.remove(a_path)
        print("Merged file saved to:", output)
    except Exception:
        print("ffmpeg not found. Keeping separate files:")
        print(" video:", v_path)
        print(" audio:", a_path)
        print("Install ffmpeg to auto-merge.")

elif choice == "4":
    # Progressive (old school)
    stream = yt.streams.filter(progressive=True, file_extension="mp4").order_by("resolution").desc().first()
    print(f"Downloading progressive: {stream.resolution}")
    path = stream.download(output_path=out_dir)
    print("Saved to:", path)

else:
    print("Invalid choice")
    sys.exit(1)