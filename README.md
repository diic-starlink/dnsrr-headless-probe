# Probe of DNS Resolver Recommender
[GitHub Repository](https://github.com/diic-starlink/dnsrr-headless-probe)
[Docker Hub](https://hub.docker.com/r/richterrobert/dnsrr-headless-probe)

The DNS Resolver Recommender (https://dns.diic-hpi.org) is a scientific tool for comparing different DoH resolvers from the user's browser. It allows users to make an informed decision on what DoH resolver they should choose. In the web version, we collect the (anonymized) measurement data upon opt-in (see [Privacy Disclosure](https://dns.diic-hpi.org/privacy.html)). 

## Headless Probe

We continously perform measurements from our own probes. This image is a probe that uses a headless Firefox and Selenium to use the web tooling for running measurements. This probe automatically selects the opt-in for the measurement. Running the measurement will cause data to be collected by us for scientific measurement purposes.

## Usage

**Pull the image**
```bash
docker pull richterrobert/dnsrr-headless-probe
```

**Run the Measurements**
```bash
docker run --rm richterrobert/dnsrr-headless-probe
```

## References

- [Imprint](https://dns.diic-hpi.org/imprint.html)
- [Chair of DIIC @ HPI](https://hpi.de/bajpai)
