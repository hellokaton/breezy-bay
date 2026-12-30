"""Browser primitives for the bridge generator.

This file is compiler input (the Python subset supported by PScript). It has no
knowledge of the scene, draw order, buttons, key bindings, camera or physics.
Wasm owns state behind an opaque handle. DOM actions are integer messages.
"""

def mount():
    canvas = document.querySelector("canvas")
    root = document.documentElement
    decoder = TextDecoder()
    handles = [None]
    runtime = {"queued": False, "audio": None, "live": False, "surface": None,
               "module": None, "state": None}
    env = {}
    measure = window.URLSearchParams(window.location.search).get("bench") == "1"

    def fatal(reason):
        runtime.live = False
        root.dataset.status = "unavailable"
        console.error(reason)

    def remember(obj):
        if obj is None:
            return 0
        return handles.push(obj) - 1

    def utf8(ptr, length):
        return decoder.decode(Uint8Array(runtime.surface.memory.buffer, ptr, length))

    def element(ptr, length):
        return document.getElementById(utf8(ptr, length))

    def resize(w, h):
        if canvas.width != w or canvas.height != h:
            canvas.width = w
            canvas.height = h

    def text(p, n, t, size):
        element(p, n).textContent = utf8(t, size)

    def attr(p, n, a, an, b, bn):
        element(p, n).setAttribute(utf8(a, an), utf8(b, bn))

    def value(p, n, number):
        e = element(p, n)
        e.value = number
        if e.type == "range":
            e.style.setProperty("--fill", str((number-float(e.min))*100/(float(e.max)-float(e.min)))+"%")

    # Only the browser device, sample buffers and scheduling clock live here.
    # Blood supplies the samples and chooses every start time, pitch and gain.
    def audio_init():
        if not window.AudioContext:
            return False
        if runtime.audio is None:
            ac = window.AudioContext()
            runtime.audio = ac
            runtime.samples = {}
            runtime.timer = None
            runtime.master = ac.createGain()
            runtime.master.gain.value = 0.82
            runtime.compressor = ac.createDynamicsCompressor()
            runtime.compressor.threshold.value = -12
            runtime.compressor.ratio.value = 4
            runtime.compressor.knee.value = 8
            runtime.compressor.attack.value = 0.004
            runtime.compressor.release.value = 0.12
            runtime.master.connect(runtime.compressor).connect(ac.destination)
            runtime.bus = ac.createGain()
            runtime.bus.connect(runtime.master)
        if runtime.audio.state == "suspended":
            runtime.audio.resume()
        return True

    def audio_time():
        return runtime.audio.currentTime

    def audio_tick():
        if runtime.live and not document.hidden:
            runtime.surface.bay_tick(runtime.state, audio_time())

    def audio_active(on):
        if runtime.audio is None:
            return
        if runtime.timer is not None:
            window.clearInterval(runtime.timer)
            runtime.timer = None
        ac = runtime.audio
        old = runtime.bus
        old.gain.setTargetAtTime(0.0, ac.currentTime, 0.012)
        window.setTimeout(lambda: old.disconnect(), 120)
        runtime.bus = ac.createGain()
        runtime.bus.connect(runtime.master)
        if on:
            runtime.timer = window.setInterval(audio_tick, 36)

    def sample(key, ptr, count, rate):
        buf = runtime.audio.createBuffer(1, count, rate)
        buf.copyToChannel(Float32Array(runtime.surface.memory.buffer, ptr, count), 0)
        runtime.samples[key] = buf

    def voice(key, when, ratio, amount, pan):
        ac = runtime.audio
        src = ac.createBufferSource()
        src.buffer = runtime.samples[key]
        src.playbackRate.value = ratio
        amp = ac.createGain()
        amp.gain.value = amount
        src.connect(amp)
        if ac.createStereoPanner:
            stereo = ac.createStereoPanner()
            stereo.pan.value = pan
            amp.connect(stereo).connect(runtime.bus)
        else:
            amp.connect(runtime.bus)
        src.start(when)

    def picture(ptr, length):
        filename = utf8(ptr, length)
        def save(blob):
            if blob is None:
                return
            a = document.createElement("a")
            url = window.URL.createObjectURL(blob)
            a.href = url
            a.download = filename
            document.body.appendChild(a)
            a.click()
            a.remove()
            window.setTimeout(lambda: window.URL.revokeObjectURL(url), 15000)
        canvas.toBlob(save, "image/png")

    def fullscreen():
        if document.fullscreenElement:
            document.exitFullscreen()
        elif document.fullscreenEnabled:
            root.requestFullscreen()

    def modal(ptr, length, show):
        target = element(ptr, length)
        if show and not target.open:
            target.showModal()
        elif not show and target.open:
            target.close()

    def query(p, n, q, size):
        params = window.URLSearchParams(window.location.search)
        return params.get(utf8(p, n)) == utf8(q, size)

    # Static translations live on the corresponding HTML elements. When a
    # language changes we keep every node, handler and open dialog in place.
    def language():
        selected = window.URLSearchParams(window.location.search).get("lang")
        if selected != "en" and selected != "zh":
            try:
                selected = window.localStorage.getItem("breezy.lang")
            except Exception:
                selected = None
        if selected == "en" or selected == "zh":
            return selected == "zh"
        return navigator.language.lower().startswith("zh")

    def preview(field):
        target = document.getElementById(field.dataset.preview)
        target.textContent = field.value.trim() or field.placeholder

    def localize(zh, save):
        root.lang = "zh-Hans" if zh else "en"
        nodes = document.querySelectorAll("[data-zh], [data-zh-label]")
        for i in range(nodes.length):
            node = nodes[i]
            if node.hasAttribute("data-zh"):
                if not node.hasAttribute("data-en"):
                    node.dataset.en = node.textContent
                node.textContent = node.dataset.zh if zh else node.dataset.en
            if node.hasAttribute("data-zh-label"):
                if not node.hasAttribute("data-en-label"):
                    node.dataset.enLabel = node.getAttribute("aria-label")
                    if node.hasAttribute("title"):
                        node.dataset.enTitle = node.title
                info = node.dataset
                node.setAttribute("aria-label", info.zhLabel if zh else info.enLabel)
                if node.hasAttribute("data-en-title"):
                    node.title = info.zhLabel if zh else info.enTitle
            if node.hasAttribute("lang"):
                node.lang = "en" if zh else "zh-Hans"
        demos = document.querySelectorAll("[data-demo]")
        for k in range(demos.length):
            link = demos[k]
            url = window.URL(link.href)
            url.searchParams.set("lang", "zh" if zh else "en")
            link.href = url.href
        fields = document.querySelectorAll("[data-preview]")
        for j in range(fields.length):
            field = fields[j]
            if not field.hasAttribute("data-en-placeholder"):
                field.dataset.enPlaceholder = field.placeholder
            field.placeholder = field.dataset.zhPlaceholder if zh else field.dataset.enPlaceholder
            preview(field)
        if save:
            tag = "zh" if zh else "en"
            try:
                window.localStorage.setItem("breezy.lang", tag)
            except Exception:
                pass
            try:
                url = window.URL(window.location.href)
                if url.searchParams.has("lang"):
                    url.searchParams.set("lang", tag)
                    window.history.replaceState(window.history.state, "", url.href)
            except Exception:
                pass

    def copy(p, n, q, size):
        source = element(p, n)
        feedback = element(q, size)
        def done(result):
            feedback.textContent = feedback.dataset.success
        def fallback(reason):
            panel = source.closest("details")
            if panel:
                panel.open = True
            selection = window.getSelection()
            selection.selectAllChildren(source)
            feedback.textContent = feedback.dataset.manual
        if navigator.clipboard and navigator.clipboard.writeText:
            navigator.clipboard.writeText(source.textContent.trim()).then(done, fallback)
        else:
            fallback(None)

    env.web_language = language
    env.web_localize = localize
    env.web_modal = modal
    env.web_query = query
    env.web_copy = copy
    env.web_resize = resize
    env.web_text = text
    env.web_attr = attr
    env.web_value = value
    env.web_audio_init = audio_init
    env.web_audio_active = audio_active
    env.web_audio_time = audio_time
    env.web_sample = sample
    env.web_voice = voice
    env.web_picture = picture
    env.web_fullscreen = fullscreen

    # These wrappers are generated solely from extern service GL.
    bind_graphics()

    def wake():
        if runtime.live and not runtime.queued and not document.hidden:
            runtime.queued = True
            window.requestAnimationFrame(frame)

    def frame(timestamp):
        runtime.queued = False
        if not runtime.live or document.hidden:
            return
        try:
            again = runtime.surface.bay_frame(runtime.state, timestamp, canvas.clientWidth,
                                               canvas.clientHeight, window.devicePixelRatio)
            if measure and again != 2:
                window.performance.clearMarks("bay.draw")
                window.performance.mark("bay.draw")
            if again:
                wake()
        except Exception as err:
            fatal(err)

    def event(tag, code, a, b, c):
        if not runtime.live:
            return False
        try:
            result = runtime.surface.bay_event(runtime.state, tag, code, a, b, c)
            if tag != 9:
                wake()
            return result
        except Exception as err:
            fatal(err)
            return False

    def pointer_start(e):
        if e.button == 0:
            canvas.setPointerCapture(e.pointerId)
            event(1, e.pointerId, e.clientX, e.clientY, e.timeStamp)

    def pointer_move(e):
        if canvas.hasPointerCapture(e.pointerId):
            event(2, e.pointerId, e.clientX, e.clientY, e.timeStamp)

    def pointer_end(e):
        event(3, e.pointerId, e.clientX, e.clientY, e.timeStamp)

    def wheel(e):
        e.preventDefault()
        event(4, e.deltaMode, e.deltaY, e.clientX, e.clientY)

    def click(e):
        source = e.target.closest("button[data-action]")
        if source:
            event(0, int(source.dataset.action), 0, 0, e.timeStamp)
        elif not e.target.closest("[data-panel], input, a"):
            event(7, 0, 0, 0, 0)

    def change(e):
        if e.target.dataset.preview:
            preview(e.target)
            event(9, 0, 0, 0, 0)
        elif e.target.dataset.action:
            event(0, int(e.target.dataset.action), float(e.target.value), 0, e.timeStamp)

    def key(e):
        if e.target.tagName == "TEXTAREA" and e.key != "Escape":
            return
        if e.metaKey or e.ctrlKey or e.altKey:
            return
        if e.key == " " and e.target.closest("a,button"):
            return
        if e.target.tagName == "INPUT" and e.key.startswith("Arrow"):
            return
        if event(6, e.keyCode, 1 if e.repeat else 0, 0, e.timeStamp):
            e.preventDefault()

    def suspend(e):
        event(8, 1 if document.hidden else 0, 0, 0, 0)

    def lost(e):
        e.preventDefault()
        event(8, 1, 0, 0, 0)
        runtime.live = False
        root.dataset.status = "loading"
        def timeout():
            if gl.isContextLost():
                root.dataset.status = "unavailable"
        window.setTimeout(timeout, 3500)

    def restore(e):
        if runtime.module is None or gl.isContextLost():
            return
        handles.length = 1
        try:
            if runtime.state:
                if not runtime.surface.bay_restore(runtime.state):
                    fatal("WebGL resources unavailable")
                    return
            else:
                start()
            if runtime.state and not gl.isContextLost():
                runtime.live = True
                root.dataset.status = "ready"
                suspend(e)
        except Exception as err:
            if not gl.isContextLost():
                fatal(err)

    def unpacked(binary):
        runtime.module = WebAssembly.Module(binary)
        restore(None)

    def start():
        wasm = WebAssembly.Instance(runtime.module, {"env":env})
        runtime.surface = wasm.exports
        if wasm.exports.__wasm_call_ctors:
            wasm.exports.__wasm_call_ctors()
        reduce_motion = window.matchMedia("(prefers-reduced-motion: reduce)").matches
        runtime.state = wasm.exports.bay_init(canvas.clientWidth, canvas.clientHeight,
                                               window.devicePixelRatio, reduce_motion)
        if not runtime.state:
            fatal("The renderer could not start")
            return
        root.dataset.fullscreen = "yes" if document.fullscreenEnabled else "no"
        canvas.addEventListener("pointerdown", pointer_start)
        canvas.addEventListener("pointermove", pointer_move)
        canvas.addEventListener("pointerup", pointer_end)
        canvas.addEventListener("pointercancel", pointer_end)
        canvas.addEventListener("lostpointercapture", pointer_end)
        canvas.addEventListener("wheel", wheel, {"passive":False})
        canvas.addEventListener("dblclick", lambda e: event(5, 0, 0, 0, 0))
        document.addEventListener("keydown", key)
        document.addEventListener("cancel", lambda e: event(7, 0, 0, 0, 0), True)
        document.addEventListener("click", click)
        document.addEventListener("input", change)
        document.addEventListener("visibilitychange", suspend)
        window.addEventListener("resize", wake)
        window.addEventListener("pageshow", wake)
        watch = ResizeObserver(wake)
        watch.observe(canvas)

    try:
        localize(language(), False)
        canvas.addEventListener("webglcontextlost", lost)
        canvas.addEventListener("webglcontextrestored", restore)
        gl = canvas.getContext("webgl2", {"alpha":False, "antialias":True, "depth":True,
                              "stencil":False, "preserveDrawingBuffer":False,
                              "powerPreference":"default"})
        if not gl:
            fatal("WebGL 2 unavailable")
            return
        raw = window.atob(document.getElementById("module").textContent.trim())
        data = Uint8Array(raw.length)
        for i in range(raw.length):
            data[i] = raw.charCodeAt(i)
        if not window.DecompressionStream:
            fatal("This browser cannot unpack gzip streams")
            return
        stream = Blob([data]).stream().pipeThrough(DecompressionStream("gzip"))
        Response(stream).arrayBuffer().then(unpacked).catch(fatal)
    except Exception as err:
        fatal(err)

mount()
