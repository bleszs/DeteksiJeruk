import {proxyRequest} from '../lib/proxy.js';

export default {fetch: request => proxyRequest(request)};
