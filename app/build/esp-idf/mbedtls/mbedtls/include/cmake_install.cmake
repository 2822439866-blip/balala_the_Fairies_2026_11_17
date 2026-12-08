# Install script for directory: T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "C:/Program Files (x86)/app")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "TRUE")
endif()

# Set path to fallback-tool for dependency-resolution.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "T:/DevEnv/espressif/tools/xtensa-esp-elf/esp-14.2.0_20260121/xtensa-esp-elf/bin/xtensa-esp32-elf-objdump.exe")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/mbedtls" TYPE FILE PERMISSIONS OWNER_READ OWNER_WRITE GROUP_READ WORLD_READ FILES
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/aes.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/aria.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/asn1.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/asn1write.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/base64.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/bignum.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/block_cipher.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/build_info.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/camellia.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ccm.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/chacha20.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/chachapoly.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/check_config.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/cipher.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/cmac.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/compat-2.x.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/config_adjust_legacy_crypto.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/config_adjust_legacy_from_psa.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/config_adjust_psa_from_legacy.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/config_adjust_psa_superset_legacy.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/config_adjust_ssl.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/config_adjust_x509.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/config_psa.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/constant_time.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ctr_drbg.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/debug.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/des.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/dhm.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ecdh.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ecdsa.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ecjpake.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ecp.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/entropy.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/error.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/gcm.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/hkdf.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/hmac_drbg.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/lms.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/mbedtls_config.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/md.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/md5.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/memory_buffer_alloc.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/net_sockets.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/nist_kw.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/oid.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/pem.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/pk.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/pkcs12.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/pkcs5.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/pkcs7.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/platform.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/platform_time.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/platform_util.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/poly1305.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/private_access.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/psa_util.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ripemd160.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/rsa.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/sha1.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/sha256.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/sha3.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/sha512.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ssl.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ssl_cache.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ssl_ciphersuites.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ssl_cookie.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/ssl_ticket.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/threading.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/timing.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/version.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/x509.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/x509_crl.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/x509_crt.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/mbedtls/x509_csr.h"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/psa" TYPE FILE PERMISSIONS OWNER_READ OWNER_WRITE GROUP_READ WORLD_READ FILES
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/build_info.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_adjust_auto_enabled.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_adjust_config_dependencies.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_adjust_config_key_pair_types.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_adjust_config_synonyms.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_builtin_composites.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_builtin_key_derivation.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_builtin_primitives.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_compat.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_config.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_driver_common.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_driver_contexts_composites.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_driver_contexts_key_derivation.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_driver_contexts_primitives.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_extra.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_legacy.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_platform.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_se_driver.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_sizes.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_struct.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_types.h"
    "T:/DevEnv/espressif/idf/v5.4.4/esp-idf/components/mbedtls/mbedtls/include/psa/crypto_values.h"
    )
endif()

