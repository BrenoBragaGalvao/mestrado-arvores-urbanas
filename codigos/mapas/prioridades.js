// Acrescenta todos os segmentos prioritários, seus identificadores e as contagens.
const fs = require('fs'),
    {
        PDFDocument,
        PDFName,
        decodePDFRawStream
    } = require('pdf-lib'),
    assert = require('assert');
const ler = nome => JSON.parse(fs.readFileSync(nome, 'utf8'));
const paleta = ['', '1 .188235 .27451', '1 .615686 0'];
const chaves = [
    [99, 87, 84, 12, 2],
    [871, 100, 43, 10, 5],
    [2345, 132, 81, 3, 2],
    [4252, 48, 70, 10, 5]
];
const docFig = async j => {
    const [t, a, b, i, l] = chaves[j], nome = 'prioridades' + j + '.pdf', geo = ler('geometrias_' + t + '.json').features;
    const doc = await PDFDocument.load(fs.readFileSync('base' + j + '.pdf'), {
        updateMetadata: false
    });
    const page = doc.getPages()[0],
        str = Buffer.from(decodePDFRawStream(page.node.Contents()).decode()).toString('latin1');
    const start = str.indexOf(' W* n\n') + 6,
        end = str.indexOf('.066667 .133333 .262745 RG\n1.318898 w', start);
    assert(start > 1100 && end > start);
    const selecionados = geo.filter(f => {
        const p = f.properties,
            ok = p.atual === 2 && p.h5 > 6 && p.d_m >= 0 && p.d_m <= 3;
        assert.equal(ok, p.cat === 1 || p.cat === 2);
        if (ok) assert.equal(p.cat, p.d_m === 0 ? 1 : 2);
        return ok;
    }).sort((u, v) => v.properties.cat - u.properties.cat || u.properties.sid - v.properties.sid);
    assert.equal(selecionados.filter(f => f.properties.cat === 1).length, i);
    assert.equal(selecionados.length, i + l);
    let v = '';
    for (const f of selecionados) {
        const p = f.properties,
            c = paleta[p.cat],
            polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
        v += '% SID ' + p.sid + '\nq\n' + c + ' RG\n' + c + ' rg\n.67 w\n/gRLs0 gs\nn';
        for (const poly of polys)
            for (const ring of poly) {
                v += ring.map(([x, y], k) => ' ' + x + ' ' + y + (k ? ' l' : ' m')).join('') + ' h';
            }
        v += '\nB*\nQ\n';
    }
    let out = str.slice(0, start) + v + str.slice(end);
    out = out.replace(/BT 1 0 0 1 [\d.]+ 373.2862 Tm \/F2\+0 17.75 Tf 21.3 TL \((Exemplos|Prioridades) para vistoria\)/, 'BT 1 0 0 1 ' + (i + l < 10 ? '399.847' : '394.6995') + ' 373.2862 Tm /F2+0 17.75 Tf 21.3 TL (' + (i + l) + ' segmentos para vistoria)');
    out = out.replace('o em planta) Tj', 'o em planta  \\(' + i + '\\)) Tj').replace('Proximidade lateral) Tj', 'Proximidade lateral  \\(' + l + '\\)) Tj');
    assert(out.includes('segmentos para vistoria'));
    assert(out.includes('em planta  '));
    assert(out.includes('lateral  '));
    if (j === 1) {
        const k = out.indexOf("2.65 w"),
            end = out.indexOf("2.45 w", k);
        assert(k > 0 && end > k);
        out = out.slice(0, k) + out.slice(k, end).replace(/\b(?:179|181|182|184|185)\.\d+\b/g, m => (Number(m) - 2.53827 * 2.1).toFixed(4)) + out.slice(end)
    }
    const original = page.node.get(PDFName.of('Contents'));
    doc.context.assign(original, doc.context.flateStream(Buffer.from(out, 'latin1')));
    fs.writeFileSync(nome, await doc.save({
        useObjectStreams: false
    }));
    console.log(t, selecionados.map(z => z.properties.sid).join(','));
};
(async () => {
    for (let j = 0; j < 4; j++) await docFig(j)
})().catch(e => {
    console.error(e);
    process.exit(1)
})
