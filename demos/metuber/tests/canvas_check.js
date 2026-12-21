const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const {test} = require('node:test');
const sandbox = {window: {}};
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync('public/plugins/filter-registry.js', 'utf8'), sandbox);
const {MeTuberFilterRegistry: registry, MeTuberCanvasFilters: filters, MeTuberPreprocess: prep} = sandbox.window;
function sample() {
    const data = new Uint8ClampedArray(5 * 5 * 4);
    for(let i=0;i<25;i++) {
        data[i*4] = i % 5 < 2 ? 20 : 230;
        data[i*4+1] = i % 5 < 2 ? 40 : 180;
        data[i*4+2] = 80;
        data[i*4+3] = 255;
    }
    return {width:5, height:5, data};
}
test('registry unique with 13 presets', () => {
    assert.equal(registry.validate().ok, true);
    assert.equal(registry.validate().count, 13);
});
test('unknown preset neutral fallback', () => assert.equal(registry.getFilter('missing'), 'none'));
test('inversion clamped', () => assert.equal(registry.getFilter('invert', {intensity:2}), 'invert(1)'));
test('edge detector finds a synthetic boundary', () => {
    const image=sample();
    filters.edgeDetect(image);
    assert.equal(image.data[(2*5+2)*4], 255);
    assert.equal(image.data[(2*5+3)*4], 0);
});
for (const name of ['cartoon','anime']) {
    test(name+' deterministic and preserves alpha', () => {
        const a=sample(), b=sample(), original=Array.from(a.data);
        filters[name](a); filters[name](b);
        assert.deepEqual(Array.from(a.data), Array.from(b.data));
        assert.notDeepEqual(Array.from(a.data), original);
        for (let i=3;i<a.data.length;i+=4) assert.equal(a.data[i],255);
    });
}
test('disabled preprocessing preserves source', () => {
    const image=sample(), before=Array.from(image.data);
    prep.settings.enabled=false;
    prep.apply(image);
    assert.deepEqual(Array.from(image.data),before);
});
