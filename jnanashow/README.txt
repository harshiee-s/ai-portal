PAGEREEL - PDF to animated explainer video
==========================================

WHAT'S IN THIS FOLDER
  PageReel.html                  The video maker
  pagereel_voice.py              Free natural voices (Microsoft Neerja / Prabhat and more)
  Start PageReel (Windows).bat   Double-click to start on Windows
  Start PageReel (Mac).command   Double-click to start on a Mac


ONE-TIME SETUP (about 3 minutes)
  1. Install Python (free): https://www.python.org/downloads/
     On Windows, tick "Add Python to PATH" on the first installer screen.
  2. That's it. The first start installs the free voice engine automatically.


EVERY TIME
  1. Double-click "Start PageReel (Windows).bat"  (or the Mac one).
     A small black window opens and PageReel opens in your browser.
  2. Keep the black window open while you make videos.
  3. In PageReel, the "Free natural voices" box shows a green dot when connected.
     Pick a voice under Voice (Neerja is chosen for Indian English by default).
  4. Upload a PDF, press "Make my video", then "Create video file".
     The MP4 includes the narration.
  5. Close the black window when you're done.

  Mac: the first time, right-click "Start PageReel (Mac).command" and choose
  Open, because macOS asks before running downloaded files.


VOICES
  English (India): Neerja (female), Neerja Expressive, Prabhat (male)
  Also free: Hindi, Kannada, Tamil, Telugu, Malayalam, Marathi, Bengali,
  Gujarati and many more. Change "Narration language" to see them.


IF SOMETHING GOES WRONG
  - Grey dot / "Not running": the black window was closed. Start it again.
  - "The voice service didn't answer": check your internet connection.
    The voices come from Microsoft's free online service.
  - Note: this uses Microsoft's voice service through the free edge-tts tool.
    It's unofficial, so Microsoft could change or block it in future.
    If that happens, PageReel still works with Google voices or device voices.

AI SCRIPT WRITING
  PageReel needs an Anthropic API key (console.anthropic.com) to write the
  teacher-style script. Without one, it makes a simple version from the text.
