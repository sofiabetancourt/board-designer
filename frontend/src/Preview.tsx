// Shows generated HTML. It is untrusted, so it goes in a locked-down iframe.
function Preview({ html }: { html: string }) {
  return (
    // An empty sandbox applies every restriction: no scripts, no forms,
    // no pop-ups, and no access to the rest of this page. Never add
    // "allow-scripts" here.
    <iframe className="preview" title="Generated screen" sandbox="" srcDoc={html} />
  )
}

export default Preview
