from pytubefix import YouTube
import os, subprocess, sys, shutil

url = input("Paste YouTube URL: ").strip()
yt = YouTube(url)
print(f"\nTitle: {yt.title}")

print("""
Choose download type:
1. Audio Only
2. Video Only (no sound)
3. Best quality — choose resolution, then merge
4. Normal YT Video (progressive mp4, max 720p)
""")
choice = input("Enter 1-4: ").strip()

out_dir = "downloads"
os.makedirs(out_dir, exist_ok=True)

if choice == "1":
    stream = yt.streams.filter(only_audio=True).order_by("abr").desc().first()
    print(f"Downloading audio: {stream.abr}")
    path = stream.download(output_path=out_dir)
    base, _ = os.path.splitext(path)
    os.rename(path, base + ".m4a")
    print("Saved to:", base + ".m4a")

elif choice == "2":
    stream = yt.streams.filter(only_video=True, file_extension="mp4").order_by("resolution").desc().first()
    print(f"Downloading video only: {stream.resolution}")
    path = stream.download(output_path=out_dir, filename_prefix="video_only_")
    print("Saved to:", path)

elif choice == "3":
    # get unique MP4 video-only streams by resolution
    video_streams = yt.streams.filter(only_video=True, file_extension="mp4").order_by("resolution").desc()
    unique = {}
    for s in video_streams:
        if s.resolution and s.resolution not in unique:
            unique[s.resolution] = s

    if not unique:
        print("No MP4 video-only streams found. Try without file_extension filter for VP9.")
        sys.exit(1)

    resolutions = list(unique.keys())
    print("\nAvailable qualities:")
    for i, res in enumerate(resolutions, 1):
        s = unique[res]
        print(f"{i}. {res} ({s.fps}fps, {s.video_codec})")

    sel = input(f"Choose 1-{len(resolutions)} [Enter for best {resolutions[0]}]: ").strip()
    if sel == "":
        video = unique[resolutions[0]]
    else:
        video = unique[resolutions[int(sel)-1]]

    audio = yt.streams.filter(only_audio=True).order_by("abr").desc().first()
    print(f"Selected Video: {video.resolution}, Audio: {audio.abr}")

    v_path = video.download(output_path=out_dir, filename="temp_video.mp4")
    a_path = audio.download(output_path=out_dir, filename="temp_audio.m4a")
    output = os.path.join(out_dir, f"{yt.title[:50].strip()}_{video.resolution}.mp4")

    if not shutil.which("ffmpeg"):
        print("ffmpeg not found. Install it to merge. Keeping separate files:")
        print(" video:", v_path)
        print(" audio:", a_path)
        sys.exit(0)

    subprocess.run(
        ["ffmpeg", "-y", "-i", v_path, "-i", a_path, "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", output],
        check=True
    )
    os.remove(v_path)
    os.remove(a_path)
    print("Merged file saved to:", output)

elif choice == "4":
    stream = yt.streams.filter(progressive=True, file_extension="mp4").order_by("resolution").desc().first()
    if not stream:
        print("No progressive stream. Use option 3.")
        sys.exit(1)
    print(f"Downloading progressive: {stream.resolution}")
    path = stream.download(output_path=out_dir)
    print("Saved to:", path)

else:
    print("Invalid choice")
