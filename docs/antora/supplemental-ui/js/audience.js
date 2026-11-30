(() => {
    const site = 'https://exa-ma.numpex.fr';
    const id = document.currentScript.dataset.measurementId;
    if (location.origin !== site || !/^G-[A-Z0-9]+$/.test(id)) return;
    if (navigator.globalPrivacyControl || navigator.doNotTrack === '1') return;
    if (!document.querySelector('link[rel="canonical"]')) return;

    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }

    gtag('consent', 'default', {
        analytics_storage: 'denied',
        ad_storage: 'denied',
        ad_user_data: 'denied',
        ad_personalization: 'denied',
    });
    gtag('set', 'url_passthrough', false);
    gtag('set', 'ads_data_redaction', true);
    gtag('set', {
        page_location: site + location.pathname,
        page_referrer: document.referrer ? new URL(document.referrer).origin : '',
    });
    gtag('js', new Date());
    gtag('config', id, {
        allow_google_signals: false,
        allow_ad_personalization_signals: false,
    });

    function recordDownload(event) {
        const link = event.target.closest('a[href]');
        if (!link || event.defaultPrevented) return;

        const { origin, pathname } = new URL(link.href);
        if (!/\.(pdf|zip)$/i.test(pathname)) return;

        const hosted = origin === site && pathname.startsWith('/_attachments/deliverables/');
        const archived = origin === 'https://github.com' &&
            /^\/numpex\/exa-ma-d7\.[13]\/releases\/download\//.test(pathname);
        if (hosted || archived) {
            gtag('event', 'deliverable_download_click', { link_url: origin + pathname });
        }
    }

    document.addEventListener('click', recordDownload);
    document.addEventListener('auxclick', (event) => {
        if (event.button === 1) recordDownload(event);
    });

    const tag = document.createElement('script');
    tag.async = true;
    tag.crossOrigin = 'anonymous';
    tag.referrerPolicy = 'no-referrer';
    tag.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(id)}`;
    document.head.append(tag);
})();
