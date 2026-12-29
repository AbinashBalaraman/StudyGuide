document.addEventListener('DOMContentLoaded', () => {
    const byId = id => document.getElementById(id);
    const input = byId('input-text'), output = byId('output-text');
    const generate = byId('generate-button'), clear = byId('clear-button');
    const download = byId('download-button');
    let controller = null, haveGuide = false, exporting = false;

    function state() {
        generate.disabled = !!controller || exporting;
        download.disabled = !haveGuide || !!controller || exporting;
        clear.disabled = exporting;
        byId('generate-spinner').classList.toggle('d-none', !controller);
        byId('pdf-spinner').classList.toggle('d-none', !exporting);
    }

    // Render the subset used by study guides as text nodes, never provider HTML.
    function renderGuide(text) {
        const fragment = document.createDocumentFragment();
        let list = null;
        for (const line of text.split(/\r?\n/)) {
            const heading = line.match(/^(#{1,6})\s+(.+)$/);
            const bullet = line.match(/^\s*[-*+]\s+(.+)$/);
            if (bullet) {
                if (!list) { list = document.createElement('ul'); fragment.append(list); }
                const item = document.createElement('li'); item.textContent = bullet[1]; list.append(item);
            } else {
                list = null;
                if (!line.trim()) continue;
                const block = document.createElement(heading ? 'h' + Math.min(heading[1].length + 1, 6) : 'p');
                block.textContent = heading ? heading[2] : line;
                fragment.append(block);
            }
        }
        output.replaceChildren(fragment);
    }

    generate.addEventListener('click', async () => {
        const topic = input.value.trim();
        haveGuide = false;
        if (!topic) { output.textContent = 'Enter a topic or some source notes.'; state(); return; }
        const pending = new AbortController();
        controller = pending;
        output.textContent = 'Preparing your study guide…'; state();
        try {
            const response = await fetch('/api/generate_questions', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({inputText: topic}), signal: pending.signal
            });
            const data = await response.json();
            if (controller !== pending) return;
            if (!response.ok || !data.questions) throw new Error(data.error || 'Unable to generate a guide.');
            renderGuide(data.questions); haveGuide = true;
        } catch (error) {
            if (controller === pending) output.textContent = error.message || 'Unable to reach the server.';
        } finally {
            if (controller === pending) controller = null;
            state();
        }
    });

    clear.addEventListener('click', () => {
        if (controller) controller.abort();
        controller = null; haveGuide = false; input.value = ''; output.replaceChildren();
        state(); input.focus();
    });

    download.addEventListener('click', async () => {
        if (!haveGuide || exporting) return;
        exporting = true; state();
        try {
            if (!window.html2canvas || !window.jspdf) { window.print(); return; }
            const canvas = await window.html2canvas(output, {scale: 1.5, backgroundColor: '#ffffff'});
            const pdf = new window.jspdf.jsPDF({unit:'mm', format:'a4'});
            const width = pdf.internal.pageSize.getWidth(), height = pdf.internal.pageSize.getHeight();
            const pagePixels = Math.max(1, Math.floor(canvas.width * height / width));
            for (let y = 0; y < canvas.height; y += pagePixels) {
                const slice = document.createElement('canvas');
                slice.width = canvas.width; slice.height = Math.min(pagePixels, canvas.height - y);
                slice.getContext('2d').drawImage(canvas, 0,y,slice.width,slice.height, 0,0,slice.width,slice.height);
                if (y) pdf.addPage();
                pdf.addImage(slice.toDataURL('image/png'), 'PNG', 0, 0, width, slice.height * width / slice.width);
            }
            pdf.save('Study-guide.pdf');
        } catch (_) {
            // Print CSS isolates the guide; browsers can save it as a vector/text PDF.
            window.print();
        } finally { exporting = false; state(); }
    });
    state();
});
